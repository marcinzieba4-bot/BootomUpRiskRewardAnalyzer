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

## HPQ 2014-2017 (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-25 from `outcome.json`, after all 208 models were built, validated (point-in-time run, controls, leak, forward-reference and self-text scans) and firewalled at 44 cutoffs, and after the
README part was committed. Every three-year window has closed. Tables: `python3 retro/generators/hpq/findings_tables_1417.py`. Excess is against SPY, in points. Yahoo books the separation of November 2015 as a
factor, so a return that crosses it (every date of 2014 and 2015 up to it) reads as if the Hewlett Packard Enterprise shares had been turned into HPQ on the day. A `call_check` hit for RICH means the date missed
the hurdle and lagged SPY.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 208 | +8.6 | +3.2 | +23.9 | 107 | 90 | +17.0 | +38.4 | -0.6 | 92 | BEAR 32, BASE 119, BULL 57 |
| CHEAP | 117 | +19.8 | +31.8 | +55.2 | 71 | 69 | +46.3 | +40.7 | -0.1 | 71 | BEAR 30, BASE 66, BULL 21 |
| FAIR | 52 | +4.0 | -20.4 | -1.4 | 4 | 4 | -1.8 | +9.5 | -28.7 | 14 | BEAR 2, BASE 46, BULL 4 |
| RICH | 39 | -13.5 | +11.9 | +29.4 | 32 | 17 | +1.7 | +66.5 | +29.2 | 7 | BASE 7, BULL 32 |
| tier BUY | 77 | +21.1 | +36.5 | +60.4 | 51 | 51 | +53.7 | +57.8 | +9.7 | 51 | BEAR 21, BASE 35, BULL 21 |
| tier ACCUMULATE | 64 | +13.3 | -6.7 | +17.6 | 22 | 20 | +24.2 | +16.1 | -20.5 | 31 | BEAR 9, BASE 53, BULL 2 |
| tier WATCHLIST | 44 | -9.5 | -18.8 | -2.0 | 18 | 14 | -6.1 | +32.3 | -0.8 | 3 | BEAR 2, BASE 24, BULL 18 |
| tier AVOID | 23 | -18.4 | +7.2 | +26.9 | 16 | 5 | -2.6 | +54.0 | +20.0 | 7 | BASE 7, BULL 16 |
| 2014 | 51 | -17.0 | -23.2 | -10.5 | 0 | 0 | -20.4 | +27.7 | -5.5 | 10 | BEAR 26, BASE 25 |
| 2015 | 53 | -7.3 | +15.9 | +35.4 | 45 | 30 | +14.7 | +75.0 | +37.1 | 9 | BEAR 6, BASE 5, BULL 42 |
| 2016 | 52 | +25.2 | +45.8 | +80.2 | 52 | 52 | +59.4 | +64.7 | +19.9 | 52 | BASE 37, BULL 15 |
| 2017 | 52 | +10.8 | -12.4 | +11.7 | 10 | 8 | +18.1 | +6.7 | -29.9 | 21 | BASE 52 |
| before the separation, CHEAP | 32 | -11.3 | -26.2 | -12.7 | 0 | 0 | -13.9 | +27.7 | -6.0 | 0 | BEAR 30, BASE 2 |
| before the separation, FAIR | 24 | -17.8 | -21.0 | -6.8 | 4 | 4 | -20.9 | +28.1 | -4.7 | 3 | BEAR 2, BASE 18, BULL 4 |
| before the separation, RICH | 39 | -13.5 | +11.9 | +29.4 | 32 | 17 | +1.7 | +66.5 | +29.2 | 7 | BASE 7, BULL 32 |
| after it, CHEAP (RICH if read as a split) | 85 | +22.9 | +39.5 | +74.4 | 71 | 69 | +53.8 | +51.2 | +6.0 | 71 | BASE 64, BULL 21 |
| after it, FAIR (RICH if read as a split) | 28 | +8.2 | -18.7 | +5.5 | 0 | 0 | +13.9 | +1.6 | -37.4 | 11 | BASE 28 |
| after it, to the recast (2015-11-06 to 2016-04-22) | 25 | +30.2 | +55.7 | +90.1 | 25 | 25 | +65.5 | +92.8 | +58.0 | 25 | BASE 4, BULL 21 |
| after the recast | 88 | +17.8 | +9.9 | +33.1 | 46 | 44 | +32.6 | +25.2 | -13.7 | 57 | BASE 88 |
| price under the floor | 53 | +24.0 | +49.0 | +82.3 | 53 | 53 | +58.8 | +74.0 | +29.3 | 53 | BASE 33, BULL 20 |
| price above the floor | 155 | +3.3 | -13.9 | +5.0 | 54 | 37 | +0.7 | +29.6 | -5.5 | 39 | BEAR 32, BASE 86, BULL 37 |

2y total return, lowest and highest: 2014-02-14 -26.2% 2016-01-29 +156.0%

What the tables suggest (to test on other tickers and periods, never rules for this archive):

- **The classes ranked the dates only after the separation.** Before it the order was upside down: the 32 CHEAP dates of 2014 and early 2015 all lagged SPY over two years (median -26pp), while 32 of the 39 RICH dates beat it
  (median +12pp). After it, 71 of 85 CHEAP dates beat SPY (median +40pp) and none of the 28 FAIR ones did.
- **The good result rests on the encoding that decides the class.** Each CHEAP date after November 2015 compares a price without the enterprise businesses with multiples that hold them. Read as a split, all 113 are RICH, and that
  reading would have missed the best entries of the range. The encoding was right here for a reason it does not measure, so this is no evidence for it.
- **The 25 dates between the separation and the recast were the best:** $9-14 a share, 6-8x the guide, a median +90% over two years, every one ahead of SPY and over the hurdle. All of them turn RICH under the split reading.
- **A price under the panic floor marked the safest entries of the range:** all 53 such dates beat SPY and cleared the hurdle (median +82%); 54 of the 155 above it beat SPY. In 2010-2013 the same line failed in 2011.
- **The RICH dates of 2015 were wrong for the holder of both companies.** The guide had fallen from $3.33 to $1.90 on separation and restructuring charges, which GAAP keeps, and on currency, and that made the multiple high.
  On the company's non-GAAP figures 33 of the range's 39 RICH dates would have been CHEAP.
- **The one-year view was the reverse for 2014 and 2015:** the median date lagged SPY by 17 and 7 points in the first year, before the recovery of 2016 and 2017.
- **2017 faded.** Ten of 52 dates beat SPY over two years, the last on 2017-07-07, at 11-13x against a 15x median.
- **Landings** are BASE on 119 dates, BULL on 57 and BEAR on 32, the first BULL landings of the series, at growth rates of 1-14%/yr instead of the 19-34%/yr of the earlier ranges.

The sample is one company over 48 months with overlapping windows and one corporate split: about two or three independent observations, not 208.

## HPQ 2018-2021 (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-25 from `outcome.json`, after all 209 models were built, validated (point-in-time run, controls, leak, forward-reference and self-text scans) and firewalled at 36 cutoffs, and after the
README part was committed. Every three-year window has closed. Tables: `python3 retro/generators/hpq/findings_tables_1821.py --split FILE`, where FILE is what `sens_hpq_2018.py SCRATCH 0` writes for the split
reading. Excess is against SPY, in points. "Read as a split" re-classifies the same dates with the days before November 2015 priced without the enterprise businesses.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 209 | +3.0 | +6.0 | +21.4 | 119 | 92 | +4.9 | +48.1 | +4.2 | 105 | BEAR 70, BASE 121, BULL 18 |
| CHEAP | 181 | -2.6 | +0.6 | +17.1 | 91 | 76 | +0.9 | +47.4 | +3.5 | 95 | BEAR 70, BASE 96, BULL 15 |
| FAIR | 28 | +27.4 | +29.4 | +39.3 | 28 | 16 | +69.3 | +49.2 | +16.8 | 10 | BASE 25, BULL 3 |
| tier BUY | 147 | -9.5 | -3.2 | +8.1 | 66 | 48 | -3.3 | +44.6 | +0.2 | 67 | BEAR 70, BASE 73, BULL 4 |
| tier ACCUMULATE | 59 | +19.5 | +32.7 | +53.1 | 50 | 44 | +45.2 | +49.9 | +19.6 | 35 | BASE 45, BULL 14 |
| tier WATCHLIST | 3 | +25.2 | +10.6 | +18.1 | 3 | 0 | +17.5 | +16.2 | -16.7 | 3 | BASE 3 |
| 2018 | 52 | -19.4 | -36.5 | -17.4 | 0 | 0 | -18.4 | +35.7 | -22.5 | 0 | BEAR 40, BASE 12 |
| 2019 | 52 | -16.6 | +11.7 | +64.0 | 40 | 44 | +19.4 | +76.3 | +30.8 | 44 | BASE 52 |
| 2020 | 53 | +29.7 | +45.3 | +81.9 | 53 | 48 | +81.2 | +66.5 | +27.0 | 35 | BASE 35, BULL 18 |
| 2021 | 52 | +12.7 | +0.2 | +2.9 | 26 | 0 | -0.7 | +24.9 | -4.8 | 26 | BEAR 30, BASE 22 |
| CHEAP before 2020-08-28 | 135 | -15.0 | +3.2 | +54.9 | 71 | 75 | +5.5 | +61.0 | +17.7 | 75 | BEAR 40, BASE 80, BULL 15 |
| CHEAP from 2021-02-26 | 45 | +11.0 | -1.3 | +0.2 | 19 | 0 | -2.3 | +24.6 | -4.3 | 19 | BEAR 30, BASE 15 |
| fiscal 2018's guide with its tax items (2018-02-23 to 11-23) | 40 | -19.6 | -37.8 | -18.4 | 0 | 0 | -20.1 | +35.5 | -27.1 | 0 | BEAR 40 |
| the Xerox proposal in HP's filings (2019-12-13 to 2020-04-03) | 17 | +5.6 | +38.5 | +81.9 | 17 | 17 | +45.5 | +47.2 | +19.2 | 17 | BASE 13, BULL 4 |
| no outlook for fiscal 2020 (2020-05-29 to 08-21) | 13 | +39.1 | +70.9 | +99.6 | 13 | 13 | +93.8 | +101.0 | +53.1 | 10 | BULL 13 |
| read as a split: CHEAP | 22 | +23.3 | +4.8 | +8.3 | 18 | 1 | +2.2 | +34.7 | +2.4 | 18 | BEAR 21, BASE 1 |
| read as a split: FAIR | 62 | -15.7 | -28.5 | -15.6 | 13 | 11 | -15.9 | +34.4 | -13.9 | 13 | BEAR 49, BASE 12, BULL 1 |
| read as a split: RICH | 125 | +5.2 | +14.3 | +54.9 | 88 | 80 | +32.6 | +59.2 | +19.6 | 74 | BASE 108, BULL 17 |
| price under the floor | 52 | -16.1 | -35.7 | -16.1 | 17 | 17 | -13.6 | +49.5 | -9.3 | 17 | BEAR 35, BASE 17 |
| price above the floor | 157 | +9.7 | +11.2 | +28.3 | 102 | 75 | +9.6 | +47.4 | +7.0 | 88 | BEAR 35, BASE 104, BULL 18 |

2y total return, lowest and highest: 2018-03-16 -33.1% 2020-03-20 +177.5%
dates that beat SPY over two years: 2019-03-01 to 2021-10-15 119 | cleared the hurdle: 2019-03-01 2020-11-27 92

What the tables suggest (to test on other tickers and periods, never rules for this archive):

- **The class did not rank the dates.** 181 of 209 dates were CHEAP; half of them (91) beat SPY over two years, median +1 point. The 28 FAIR dates did better: all beat SPY (median +29 points). A label that is almost always
  on says little, and here the separation keeps it on (README, "HPQ 2018-2021").
- **The tax year is the clearest failure.** From February to November 2018 the guided GAAP EPS held one-off tax benefits, so the share looked like 8-9x earnings and stood at or near its floor. All 40 dates lagged SPY over two
  years (median -38 points) and landed in BEAR. To test elsewhere: a guide lifted by one-off tax items marks a weaker CHEAP.
- **The price under the panic floor failed for the same reason.** 17 of 52 such dates beat SPY; the 35 that did not all fall in 2018. In 2014-2017 the same line had marked the best entries.
- **The weakest numbers came with the best entries.** The 13 dates after the fiscal 2020 outlook was withdrawn, at 7-9x a stale $2.07, returned a median +100% over two years, all ahead of SPY and all BULL. The 2020 dates as a
  whole: 53 of 53 ahead, median +82%.
- **The Xerox months were good entries too** (17 of 17 ahead over two years), but they include the March 2020 low, so the offer and the crash can't be told apart.
- **2021 faded.** At 8-12x a guide lifted by pandemic demand, no date of 2021 cleared the hurdle, and the median CHEAP date from the end of February on returned about 0% over two years.
- **The split reading would not have ranked them better.** Its 125 RICH dates beat SPY by a median 14 points and its 62 FAIR ones lagged by 29. Neither encoding is supported by these outcomes.
- **Landings** are BASE on 121 dates, BEAR on 70 and BULL on 18.

The sample is one company over 48 months with overlapping windows, one tax reform and one pandemic: about two or three independent observations, not 209.

## HPQ 2022-2026 (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-25 from `outcome.json`, after all 259 models were built, validated (point-in-time run, controls, leak, forward-reference and self-text scans) and firewalled at 35 cutoffs, and after the
README part was committed. Prices run to the close of 2026-12-24, so windows are still open: one year is closed to 2025-12-19 (207 dates), two years to 2024-12-20 (155) and three years to 2023-12-22 (103). Each row says how many of its
dates each column holds. Tables: `python3 retro/generators/hpq/findings_tables_2226.py`. Excess is against SPY, in points.

| dates | n (1y / 2y / 3y closed) | median 1y total return | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 259 (207 / 155 / 103) | -0.4 | -14.9 | -42.1 | -8.8 | 0 | 13 | -9.3 | -8.4 | -72.2 | 97 | BEAR 19, BASE 126, BULL 10 |
| CHEAP | 61 (45 / 45 / 45) | -8.9 | -12.6 | -27.0 | +3.9 | 0 | 9 | -14.7 | -9.5 | -64.1 | 9 | BEAR 19, BASE 26 |
| FAIR | 38 (29 / 18 / 15) | +21.6 | -2.0 | -49.5 | +5.2 | 0 | 0 | +5.2 | +17.5 | -54.5 | 0 | BASE 18 |
| RICH | 160 (133 / 92 / 43) | +3.0 | -18.1 | -51.1 | -11.9 | 0 | 4 | -9.8 | -12.5 | -90.0 | 88 | BASE 82, BULL 10 |
| tier BUY | 48 (46 / 46 / 46) | -10.6 | -12.9 | -27.5 | +3.8 | 0 | 9 | -14.9 | -9.6 | -64.2 | 9 | BEAR 19, BASE 27 |
| tier ACCUMULATE | 24 (9 / 6 / 6) | +42.1 | +4.3 | -46.5 | +13.7 | 0 | 0 | +13.1 | +33.1 | -51.5 | 0 | BASE 6 |
| tier WATCHLIST | 46 (38 / 30 / 27) | +17.4 | -9.1 | -51.0 | +1.7 | 0 | 3 | +7.7 | -2.3 | -82.7 | 16 | BASE 26, BULL 4 |
| tier AVOID | 141 (114 / 73 / 24) | -2.2 | -22.4 | -52.4 | -13.9 | 0 | 1 | -18.3 | -16.1 | -91.5 | 72 | BASE 67, BULL 6 |
| 2022 | 52 (52 / 52 / 52) | -5.3 | -12.1 | -26.0 | +8.4 | 0 | 13 | -11.1 | -7.6 | -66.6 | 11 | BEAR 19, BASE 28, BULL 5 |
| 2023 | 52 (52 / 52 / 51) | +14.8 | -11.6 | -46.4 | -1.9 | 0 | 0 | +10.3 | -10.1 | -82.8 | 38 | BASE 48, BULL 4 |
| 2024 | 52 (52 / 51 / 0) | -18.9 | -35.4 | -60.3 | -20.2 | 0 | 0 | -29.9 | - | - | 48 | BASE 50, BULL 1 |
| 2025 | 52 (51 / 0 / 0) | +3.9 | -18.1 | - | - | 0 | 0 | - | - | - | 0 | - |
| 2026 | 51 (0 / 0 / 0) | - | - | - | - | 0 | 0 | - | - | - | 0 | - |
| CHEAP in 2022 | 45 (45 / 45 / 45) | -8.9 | -12.6 | -27.0 | +3.9 | 0 | 9 | -14.7 | -9.5 | -64.1 | 9 | BEAR 19, BASE 26 |
| CHEAP from 2026 | 16 (0 / 0 / 0) | - | - | - | - | 0 | 0 | - | - | - | 0 | - |
| RICH on the fiscal 2023 guide (2022-11-25 to 2023-05-26) | 27 (27 / 27 / 27) | +6.3 | -21.1 | -34.8 | +16.2 | 0 | 4 | +14.8 | -19.6 | -94.9 | 23 | BASE 18, BULL 9 |
| Q2 and Q3 FY24 prints (2024-05-31 to 11-22) | 26 (26 / 26 / 0) | -23.8 | -40.3 | -49.0 | -13.4 | 0 | 0 | -33.8 | - | - | 26 | BASE 25, BULL 1 |
| price up to 25% above the floor | 51 (31 / 26 / 26) | +0.8 | -13.3 | -21.2 | +24.2 | 0 | 9 | +9.4 | +10.1 | -68.8 | 9 | BEAR 1, BASE 25 |
| price over 60% above the floor | 75 (57 / 52 / 24) | -2.9 | -26.2 | -42.0 | -5.8 | 0 | 2 | -29.2 | -20.2 | -97.8 | 50 | BASE 44, BULL 8 |
| on the non-GAAP ranges: CHEAP | 175 (140 / 112 / 96) | +3.8 | -12.8 | -37.8 | -2.7 | 0 | 13 | -0.8 | -8.4 | -70.5 | 54 | BEAR 19, BASE 84, BULL 9 |
| on the non-GAAP ranges: FAIR | 49 (34 / 16 / 6) | +5.7 | -13.7 | -59.6 | -15.6 | 0 | 0 | -19.1 | -1.8 | -78.3 | 16 | BASE 15, BULL 1 |
| on the non-GAAP ranges: RICH | 35 (33 / 27 / 1) | -26.0 | -40.8 | -48.3 | -13.2 | 0 | 0 | -33.7 | -11.1 | -94.9 | 27 | BASE 27 |

2y total return, lowest and highest: 2024-03-22 -31.5% 2022-10-14 +55.6%
dates that beat SPY over two years: 0 | cleared the hurdle: 13 2022-09-01 to 2022-12-23

What the tables suggest (to test on other tickers and periods, never rules for this archive):

- **No scored date beat SPY over two years.** 0 of 155, a median 42 points behind on a median total return of -9%. Every class did badly, so a RICH label could hardly be wrong and a CHEAP one could hardly be right.
- **RICH held, partly for that reason.** 88 of 92 scored RICH dates missed both the hurdle and SPY. RICH dates also lost more than CHEAP ones over two years (median -12% against +4%), so the order was right as well.
- **CHEAP failed in 2022.** 9 of 45 dates cleared the hurdle, all from September to November 2022, and none beat SPY. The class rested on GAAP guides of $3.51-3.97; the next range was $2.42. Peak-demand guides made the share look cheap, as in 2021.
- **The cut in the guide came with the better entries.** The 27 RICH dates on the first fiscal 2023 range returned a median +16% over two years, more than the 45 CHEAP dates before them. Still 35 points behind SPY.
- **The clearest warning was mid-2024.** At 12-14x, the 78th to 92nd percentile, all 26 dates lost to SPY by a median 49 points, with a median total return of -13%.
- **A price near the floor marked the better entries again.** Up to 25% above the floor: a median +24% over two years on 26 scored dates. More than 60% above it: -6% on 52. Neither group beat SPY.
- **GAAP or non-GAAP: the outcomes lean to GAAP here.** On the company's non-GAAP ranges 112 scored dates would be CHEAP; 13 cleared the hurdle and none beat SPY. That is one period in which everything lagged, not evidence for the basis.
- **CHEAP came back in January 2026, too late to score.** The 16 dates from 2026-01-23 to 05-15 have closed six-month windows only: a median +65%, all ahead of SPY. The two-year windows close in 2028.
- **Landings** on the scored dates are BASE on 126, BEAR on 19 and BULL on 10.

The sample is one company with overlapping windows, one inventory correction after the pandemic and a strong index: about two independent observations, not 155.

## HPQ across 2008-2026 (HINDSIGHT — hypotheses, never inputs)

990 weekly dates, 2008-01-04 to 2026-12-18, none refused. 886 have a closed two-year window (to 2024-12-20) and 834 a three-year one. Numbers and tables: `python3 retro/tools/all_years_summary.py HPQ` (`--check` proves the tables below).
A call is right as `retro_tool.py` scores it: CHEAP clears 15% a year or beats SPY, RICH does neither, FAIR lands within 15 points of SPY. "The same call on every date" is what the label would score without any selection.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 657 | 297 (45%) | 41% | +12.6% | -11.8 | 41% |
| FAIR | 98 | 24 (24%) | 21% | +9.3% | -18.5 | 33% |
| RICH | 131 | 95 (73%) | 59% | -4.2% | -38.8 | 24% |
| All | 886 | 416 (47%) |  | +9.4% | -18.8 | 38% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.46-49.13 | 52/0/0 | +10.1% | +16.2 | 2 | 35 of 52 |
| 2009 | 26.98-52.87 | 53/0/0 | -5.4% | -48.4 | 9 | 9 of 53 |
| 2010 | 38.00-53.90 | 52/0/0 | -53.6% | -81.8 | 0 | 0 of 52 |
| 2011 | 22.32-48.67 | 52/0/0 | -27.5% | -59.1 | 0 | 0 of 52 |
| 2012 | 11.94-29.59 | 52/0/0 | +76.9% | +26.8 | 40 | 40 of 52 |
| 2013 | 15.14-28.19 | 53/0/0 | +31.1% | +7.3 | 26 | 38 of 53 |
| 2014 | 27.70-40.70 | 24/20/7 | -10.5% | -23.2 | 0 | 10 of 51 |
| 2015 | 11.51-40.67 | 17/4/32 | +35.4% | +15.9 | 30 | 9 of 53 |
| 2016 | 9.42-15.87 | 52/0/0 | +80.2% | +45.8 | 52 | 52 of 52 |
| 2017 | 14.73-22.02 | 24/28/0 | +11.7% | -12.4 | 8 | 21 of 52 |
| 2018 | 19.65-25.83 | 52/0/0 | -17.4% | -36.5 | 0 | 0 of 52 |
| 2019 | 16.24-23.74 | 52/0/0 | +64.0% | +11.7 | 44 | 44 of 52 |
| 2020 | 13.95-24.59 | 32/21/0 | +81.9% | +45.3 | 48 | 35 of 53 |
| 2021 | 24.34-37.67 | 45/7/0 | +2.9% | +0.2 | 0 | 26 of 52 |
| 2022 | 24.92-39.89 | 45/1/6 | +8.4% | -26.0 | 13 | 11 of 52 |
| 2023 | 25.70-32.79 | 0/14/38 | -1.9% | -46.4 | 0 | 38 of 52 |
| 2024 | 27.81-38.13 | 0/3/48 | -20.2% | -60.3 | 0 | 48 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 584 | +8.6% | -17.6 | 38% |
| tier ACCUMULATE | 129 | +32.1% | +10.9 | 56% |
| tier WATCHLIST | 77 | -0.3% | -23.6 | 27% |
| tier AVOID | 96 | -9.9% | -43.8 | 17% |
| price below the EPP floor | 350 | +20.2% | -13.7 | 45% |
| price above the EPP floor | 536 | +4.9% | -20.1 | 33% |
| CHEAP on the highest EPS of the history | 188 | -12.9% | -40.6 | 28% |
| CHEAP on a lower EPS | 469 | +28.1% | -5.2 | 46% |
| label holds in every robustness variant | 519 | +9.8% | -17.8 | 41% |
| label changes in some variant | 367 | +9.1% | -19.1 | 33% |

What the whole series suggests:

- **The model as a whole did not beat a coin on HPQ.** 416 of 886 calls were right (47%). CHEAP was right on 45% of its dates, against 41% for calling every date CHEAP: a small edge, on a label that covers three quarters of the dates.
- **RICH and AVOID carried the information.** RICH was right on 73% of 131 dates, against 59% for calling every date RICH; AVOID dates trailed SPY by a median 44 points and 17% beat it. Both are a story of periods: all 32 RICH dates of 2015 were wrong,
  before the separation, and all 86 of 2023 and 2024 were right.
- **CHEAP on a record EPS was the trap.** Where the EPS in use was the highest of the history (188 dates, all in 2008-2011 and 2021) the median two-year return was -13% and 28% beat SPY. On a lower EPS (469 dates) it was +28% and 46%.
  This is the most useful split of the series, and the one to test on other cyclical hardware makers.
- **ACCUMULATE did better than BUY:** a median +32% over two years on 129 dates, against +9% on 584. 77 of the 129 fall in 2017 and 2020, so this may be the period rather than the tier.
- **The plain signals ranked better than the built ones.** Within the year, a lower entry price went with a higher two-year return in 14 of 17 years, a lower P/E percentile and Ratio B in 13. The proxy composite pointed the wrong way in 10 of 17: the better
  the quarterly signals looked, the lower the return that followed. Over all dates the entry price ranks at -0.75, but that compares prices from before and after the separation.
- **A price under the panic floor** returned a median +20% against +5% above it, but failed for whole years (2009-2011 and 2018: 153 dates, none beat SPY).
- **The results come in blocks of years.** 2009-2011, 2014, 2018 and 2022-2024 have not one date ahead of SPY; on every date of 2016 and 2020 HPQ was ahead.
- **Robust labels were right more often** (53% against 39%), with almost the same median return.

Limits: one company, chosen because it was once among the largest holdings of the index; overlapping windows; two companies in the price until November 2015 and a P/E window that mixes both bases until October 2025; returns across the separation
read as if the distributed shares had been turned into HPQ on the day; and an index that rose strongly in most windows. About eight to ten independent two-year observations, not 886.
