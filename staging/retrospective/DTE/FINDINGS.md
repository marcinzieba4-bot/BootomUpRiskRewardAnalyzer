# DTE 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/dte/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock went from $43.00 on 2008-01-04 to $24.05 on 2009-03-06 (8.3x the FY2009 operating guide's midpoint) and ended 2009 at $43.59.
Every one of the 105 dates had a positive two-year total return (+7.5% to +116.3%) and 90 of them beat SPY: a regulated Michigan utility
fell less than the market in 2008 and recovered with it. Dates before August 2008 earned +7.5% to +27.5% over two years (none cleared the
15%/yr hurdle); from the Q2 2008 print on, 2-year returns were +17% to +116%, and every date of 2009 but two cleared the hurdle. Calls held on
93 of 105 dates: CHEAP 92 of 92, FAIR 1 of 3, RICH 0 of 10.

## Observations (hypotheses)

1. **The ten RICH and AVOID calls of 2008-01-04 to 2008-03-07 did not hold** (+7.5% to +24.7% over two years: none cleared the hurdle, but
   all ten beat SPY, and the check asks a RICH call to lag the benchmark too). Seven of them rest on FY06's GAAP $2.45 (16.9-18.1x), the year
   that carries synthetic fuel's reserves, impairments and partners' losses, because every 2007 range excluded synthetic fuel while it was
   still in continuing operations; the other three on FY08E $2.90 against a 14.0x median. The display-only 2007 range ($2.50-2.65, then "at
   least $2.70") gave the same class (0 classes in the sensitivity), so the miss is the multiple, not the anchor's basis. As in the AEP
   findings, a utility that "held" a RICH call against the hurdle still beat an index buyer.
2. **Every CHEAP call held, but the class turned CHEAP for a mechanical reason.** From the FY2007 10-K (2008-03-14) the window carries
   2003-2005 at the restated synthetic-fuel-free EPS ($1.53-1.63) against $27-45 prices, so its median rose from 14.0x to 16.3x and the
   stock read CHEAP at 13-15x on the same FY2008 guide that had read RICH a week earlier. Keeping 2003-2005 with synthetic fuel moves 49 of
   those classes to FAIR or RICH (the batch's deciding call, decided before any outcome and pointing the way that held). Hypothesis: a
   restatement that strips a subsidized business out of past years lowers the stock's own past EPS and raises its own past multiples, and
   so manufactures cheapness on the own-history scale; it should be tested where such a restatement did not coincide with a market trough.
3. **CHEAP calls before August 2008 held without clearing the hurdle** (CHEAP and ACCUMULATE or WATCHLIST, 2008-03-14 to 2008-07-25: +11.8%
   to +27.5%, all beat SPY), while **CHEAP and BUY from the Q2 2008 print** (BASE read Q2 2008's +33% reported revenue against the year-ago
   quarter restated without synthetic fuel) earned +17% to +69%, 12 of 22 clearing the hurdle. Revenue-driven BASE was noisy (it swung to
   -25% in Q2 2009) but the tier change came near the start of the drawdown, not at its end.
4. **The 2009 CHEAP calls were the batch's best** (28 BUY dates, 2009-01-02 to 2009-07-10: +37% to +116%, every one cleared the hurdle; 21
   ACCUMULATE dates to 2009-12-04: +33% to +68%). FY09E $2.90 (34 dates) cleared the hurdle on all 34. The guide was raised to $3.20-3.40 in
   October 2009 and the stock still read CHEAP at 11-13x.
5. **The three FAIR dates of December 2009** (13.0-13.5x on FY09E $3.30) earned +28.8% to +32.8%; one held. A 16.3x median inflated by the
   restated 2003-2005 years kept the stock near FAIR as it recovered; on a median without them those dates read RICH (the sensitivity), and
   would have been wrong.
6. **BEAR was never close.** BEAR sat at -55.0%/yr from 2008-03-14 (the 2002-2003 seam: 2002's $3.62 with synthetic fuel, 2003's $1.63
   without it), and no date landed on BEAR at two years (BASE 88, BULL 17); the 2008-2009 drawdowns were -35% to -48% from the 2008 dates.
   A seam that sets the worst year is not a stress case for the business.
7. Profile drift: today's profile reads DTE as DURABLE, risk 1 (a regulated Michigan utility); on these dates the filings gave DURABLE, risk 2
   and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-03-07) | 10 | +12.8% | +7.5% to +24.7% | 0 | 10 | -17.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-07-25) | 12 | +25.1% | +17.2% to +27.5% | 0 | 12 | -7.2% | 12 |
| class CHEAP, legacy tier WATCHLIST (2008-05-16 to 2008-07-11) | 8 | +16.4% | +11.8% to +22.3% | 0 | 8 | -8.2% | 8 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +34.8% | +17.3% to +69.3% | 12 | 15 | +22.7% | 22 |
| FY07E $2.45 (2008-01-04 to 2008-02-15) | 7 | +10.6% | +7.5% to +13.1% | 0 | 7 | -20.2% | 0 |
| FY08E $2.90 (2008-02-22 to 2008-04-25) | 10 | +24.7% | +17.2% to +27.1% | 0 | 10 | -8.3% | 7 |
| FY08E $3.00 (2008-05-02 to 2008-12-26) | 35 | +24.6% | +11.8% to +69.3% | 12 | 28 | +3.7% | 35 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +10.6% | +7.5% to +13.1% | 0 | 7 | -20.2% | 0 |
| latest print Q4 2007 (2008-02-22 to 2008-04-25) | 10 | +24.7% | +17.2% to +27.1% | 0 | 10 | -8.3% | 7 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +17.6% | +11.8% to +27.5% | 0 | 13 | -7.1% | 13 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +24.6% | +17.3% to +69.3% | 3 | 13 | +4.9% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +41.2% | +32.8% to +46.0% | 9 | 2 | +27.9% | 9 |
3y (52 dates with one): 12 of 52 cleared, 51 beat SPY; range +19.3% to +89.3%
1y range -33.8 32.7 excess 2y -20.9 39.4
drawdown -47.8 -35.5

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 28 | +79.5% | +37.0% to +116.3% | 28 | 20 | +54.8% | 28 |
| class CHEAP, legacy tier ACCUMULATE (2009-07-17 to 2009-12-04) | 21 | +50.6% | +33.1% to +67.8% | 21 | 21 | +36.6% | 21 |
| class FAIR, legacy tier WATCHLIST (2009-12-11 to 2009-12-24) | 2 | +32.8% | +28.8% to +32.8% | 1 | 2 | +11.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2009-12-18 to 2009-12-18) | 1 | +30.2% | +30.2% to +30.2% | 0 | 1 | +14.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2009-12-31 to 2009-12-31) | 1 | +35.2% | +35.2% to +35.2% | 1 | 1 | +13.6% | 1 |
| FY08E $3.00 (2009-01-02 to 2009-02-20) | 8 | +47.2% | +37.0% to +75.1% | 8 | 0 | +33.6% | 8 |
| FY09E $2.90 (2009-02-25 to 2009-10-16) | 34 | +73.2% | +46.9% to +116.3% | 34 | 34 | +50.2% | 34 |
| FY09E $3.30 (2009-10-23 to 2009-12-31) | 11 | +35.3% | +28.8% to +53.5% | 9 | 11 | +22.6% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +47.2% | +37.0% to +75.1% | 8 | 0 | +33.6% | 8 |
| latest print Q4 2008 (2009-02-25 to 2009-04-24) | 9 | +88.1% | +79.9% to +116.3% | 9 | 9 | +64.8% | 9 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +75.3% | +60.3% to +93.2% | 13 | 13 | +51.6% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +51.1% | +46.9% to +57.4% | 13 | 13 | +37.2% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +35.3% | +28.8% to +53.5% | 8 | 10 | +22.6% | 8 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +52.2% to +151.5%
1y range 6.9 96.1 excess 2y -13.1 42.5
drawdown -35.5 -9.2
landing {'BASE': 88, 'BULL': 17}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated Michigan utility; data-center docke'}

# DTE 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE 2010-2013"). Hypotheses only; none may feed `retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of
any ticker. Tables: `python3 retro/generators/dte/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The stock went from $43.16 on 2010-01-08 to $66.39 on 2013-12-31, and every one of the 209 dates had a positive two-year total return
(+17.7% to +61.1%); the drawdowns within two years were shallow (-12% to -19%). 2010 and 2011 dates earned +25% to +61% and nearly all
cleared the 15%/yr hurdle; 2012 dates +29% to +59% (but only 16 of 52 beat SPY); 2013 dates +18% to +54%, mostly under the hurdle while
beating SPY. Calls held on 157 of 209: CHEAP 81 of 101, FAIR 74 of 86, RICH 2 of 22. BEAR was never reached (BASE 147, BULL 62).

## Observations (hypotheses)

1. **The CHEAP calls of 2010-2011 were right and paid** (CHEAP 80 of 80 held over 2010-2011; 2-year returns +27% to +61%, 72 of 80
   cleared the hurdle). They rest on operating guides of $3.55-3.62 at 11-14x against a 15-16x own-history median, the median held up by
   2003-2005's restated synthetic-fuel-free EPS (the 2008 deciding call, 184 classes here): the mechanism that made 2008-2009's CHEAP calls
   held again in a rising market.
2. **The 22 RICH calls failed on 20** (2012-04-27 to 2012-10-19, 2013-01-25 to 2013-02-15, two in late 2013: +20% to +54% over two years,
   most clearing the hurdle). A regulated utility re-rating with the sector beat the class's "lag the benchmark and the hurdle" test; as in
   the AEP and D findings, RICH on a utility at 15-17x its guide was not a sell.
3. **The CHEAP calls of February-July 2013 failed (1 of 21 held: +17.7% to +36.5%, none beat SPY).** On the FY2012 10-K's date
   (2013-02-21) the class flipped from RICH to CHEAP at 16.2x the FY2013 guide; the report's BEAR scenario EPS rose from $0.79 to $3.52 as the
   FY2012 vintage's ten years start with 2003, so 2002 (with synthetic fuel, $3.62) leaves and with it the 2002-2003 seam that had set BEAR.
   Hypothesis: when a seam that sets the worst year rolls out of the ten-year history, the downside shrinks mechanically and the class
   turns CHEAP without any change in the business; the window's median (14.9x) did not move.
4. **FAIR held on 74 of 86**, mostly the 2012 WATCHLIST dates (30 of 30) and 2013 FAIR dates that beat SPY; eight of the twelve misses were
   FAIR dates of 2011 that cleared the hurdle by a wide margin (+31% to +54%).
5. **The batch's own calls moved little.** Every 2009-2013 adjustment read as a one-off (GAAP throughout moves 44 classes), the two operating
   EPS restatements (0 classes) and the guides (37 classes without them); the classes are driven by the inherited 2003-2005 seam, the frozen
   signals (133 classes at BEAR) and the window (a five-year window moves 187).
6. Profile drift: today's profile reads DTE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no theme on the watch
   list. Nothing of it enters a model.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2010-01-08 to 2010-02-19) | 3 | +32.0% | +31.8% to +34.4% | 1 | 3 | +13.4% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-22 to 2010-10-22) | 31 | +35.0% | +26.8% to +43.6% | 24 | 30 | +15.3% | 31 |
| class FAIR, legacy tier ACCUMULATE (2010-04-23 to 2010-04-23) | 1 | +24.8% | +24.8% to +24.8% | 0 | 1 | +7.7% | 1 |
| class CHEAP, legacy tier BUY (2010-05-07 to 2010-12-31) | 17 | +39.7% | +31.4% to +46.6% | 16 | 17 | +20.7% | 17 |
| FY09E $3.30 (2010-01-08 to 2010-02-19) | 7 | +38.2% | +31.8% to +39.3% | 5 | 7 | +18.7% | 6 |
| FY10E $3.55 (2010-02-24 to 2010-04-23) | 9 | +31.3% | +24.8% to +34.6% | 3 | 9 | +13.0% | 9 |
| FY10E $3.62 (2010-04-29 to 2010-10-22) | 26 | +36.5% | +26.8% to +43.6% | 23 | 25 | +15.8% | 26 |
| FY10E $3.60 (2010-10-29 to 2010-12-31) | 10 | +41.9% | +38.4% to +46.6% | 10 | 10 | +25.4% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +38.2% | +31.8% to +39.3% | 5 | 7 | +18.7% | 6 |
| latest print Q4 2009 (2010-02-24 to 2010-04-23) | 9 | +31.3% | +24.8% to +34.6% | 3 | 9 | +13.0% | 9 |
| latest print Q1 2010 (2010-04-29 to 2010-07-23) | 13 | +34.3% | +26.8% to +40.8% | 10 | 13 | +13.4% | 13 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +39.0% | +32.6% to +43.6% | 13 | 12 | +18.1% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +41.9% | +38.4% to +46.6% | 10 | 10 | +25.4% | 10 |
3y (52 dates with one): 52 of 52 cleared, 44 beat SPY; range +53.1% to +73.0%
1y range 5.5 25.4 excess 2y -2.3 27.2
drawdown -16.2 -16.2

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-09-30) | 13 | +45.6% | +41.0% to +61.1% | 13 | 8 | +31.4% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-10 to 2011-11-25) | 19 | +47.9% | +38.3% to +55.8% | 19 | 13 | +25.8% | 19 |
| class FAIR, legacy tier ACCUMULATE (2011-04-28 to 2011-12-30) | 19 | +42.5% | +31.0% to +54.2% | 18 | 13 | +26.3% | 12 |
| class FAIR, legacy tier WATCHLIST (2011-12-23 to 2011-12-23) | 1 | +30.8% | +30.8% to +30.8% | 0 | 0 | +22.8% | 0 |
| FY10E $3.60 (2011-01-07 to 2011-02-04) | 5 | +43.3% | +41.0% to +47.7% | 5 | 5 | +25.0% | 5 |
| FY11E $3.55 (2011-02-10 to 2011-10-28) | 38 | +47.1% | +38.3% to +61.1% | 38 | 29 | +26.3% | 32 |
| FY11E $3.60 (2011-11-04 to 2011-12-30) | 9 | +38.7% | +30.8% to +47.9% | 7 | 0 | +28.4% | 7 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +43.3% | +41.0% to +47.7% | 5 | 5 | +25.0% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-21) | 11 | +49.2% | +45.9% to +55.8% | 11 | 11 | +24.4% | 11 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +45.8% | +39.1% to +54.2% | 13 | 13 | +25.0% | 7 |
| latest print Q2 2011 (2011-07-29 to 2011-10-28) | 14 | +45.6% | +38.3% to +61.1% | 14 | 5 | +31.6% | 14 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +38.7% | +30.8% to +47.9% | 7 | 0 | +28.4% | 7 |
3y (52 dates with one): 52 of 52 cleared, 40 beat SPY; range +56.9% to +78.3%
1y range 10.6 35.8 excess 2y -20.6 35.2
drawdown -16.2 -12.2

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2012-01-06 to 2012-02-10) | 6 | +32.9% | +31.1% to +35.9% | 4 | 1 | +26.0% | 5 |
| class FAIR, legacy tier WATCHLIST (2012-02-17 to 2012-12-28) | 30 | +41.3% | +32.0% to +59.2% | 29 | 11 | +23.2% | 30 |
| class RICH, legacy tier WATCHLIST (2012-04-27 to 2012-07-20) | 13 | +41.4% | +33.5% to +48.0% | 13 | 3 | +20.0% | 0 |
| class RICH, legacy tier AVOID (2012-07-27 to 2012-10-19) | 3 | +32.7% | +28.6% to +33.8% | 2 | 0 | +15.7% | 1 |
| FY11E $3.60 (2012-01-06 to 2012-02-10) | 6 | +32.9% | +31.1% to +35.9% | 4 | 1 | +26.0% | 5 |
| FY12E $3.80 (2012-02-17 to 2012-10-19) | 36 | +40.1% | +28.6% to +48.0% | 34 | 13 | +22.1% | 21 |
| FY12E $3.90 (2012-10-25 to 2012-12-28) | 10 | +45.0% | +38.6% to +59.2% | 10 | 1 | +23.8% | 10 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +32.9% | +31.1% to +35.9% | 4 | 1 | +26.0% | 5 |
| latest print Q4 2011 (2012-02-17 to 2012-04-20) | 10 | +41.3% | +36.0% to +47.3% | 10 | 9 | +25.0% | 10 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +41.4% | +33.5% to +48.0% | 13 | 3 | +20.0% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +35.3% | +28.6% to +42.8% | 11 | 1 | +20.3% | 11 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +45.0% | +38.6% to +59.2% | 10 | 1 | +23.8% | 10 |
3y (52 dates with one): 22 of 52 cleared, 21 beat SPY; range +36.9% to +84.7%
1y range 11.5 34.8 excess 2y -16.7 10.5
drawdown -12.2 -12.2

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-12-31) | 22 | +28.3% | +17.9% to +53.9% | 3 | 18 | +20.7% | 21 |
| class RICH, legacy tier AVOID (2013-01-25 to 2013-02-15) | 4 | +48.4% | +34.8% to +53.8% | 4 | 3 | +21.7% | 0 |
| class CHEAP, legacy tier BUY (2013-02-21 to 2013-06-28) | 15 | +25.2% | +18.8% to +36.5% | 1 | 0 | +18.9% | 1 |
| class FAIR, legacy tier ACCUMULATE (2013-04-19 to 2013-10-04) | 4 | +22.6% | +19.1% to +32.2% | 1 | 3 | +23.0% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-26 to 2013-07-12) | 5 | +20.1% | +17.7% to +24.1% | 0 | 0 | +11.6% | 0 |
| class CHEAP, legacy tier WATCHLIST (2013-07-19 to 2013-07-19) | 1 | +18.0% | +18.0% to +18.0% | 0 | 0 | +14.1% | 0 |
| class RICH, legacy tier WATCHLIST (2013-08-02 to 2013-11-15) | 2 | +22.3% | +19.8% to +22.3% | 0 | 1 | +16.5% | 1 |
| FY12E $3.90 (2013-01-04 to 2013-02-15) | 7 | +49.7% | +34.8% to +53.9% | 7 | 6 | +23.1% | 3 |
| FY13E $4.00 (2013-02-21 to 2013-04-26) | 10 | +25.6% | +19.1% to +36.5% | 1 | 0 | +18.6% | 1 |
| FY13E $4.05 (2013-05-03 to 2013-12-31) | 36 | +25.4% | +17.7% to +32.2% | 1 | 19 | +19.8% | 22 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +49.7% | +34.8% to +53.9% | 7 | 6 | +23.1% | 3 |
| latest print Q4 2012 (2013-02-21 to 2013-04-19) | 9 | +25.6% | +19.1% to +36.5% | 1 | 0 | +18.6% | 1 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +20.1% | +17.7% to +27.0% | 0 | 0 | +17.4% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +25.9% | +17.9% to +32.2% | 1 | 9 | +20.4% | 13 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +27.2% | +22.3% to +31.1% | 0 | 10 | +19.7% | 9 |
3y (53 dates with one): 16 of 53 cleared, 49 beat SPY; range +30.5% to +64.8%
1y range 7.1 38.7 excess 2y -19.4 15.3
drawdown -19.4 -12.2
landing {'BASE': 147, 'BULL': 62}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated Michigan utility; data-center docke'}

# DTE 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE 2014-2017"). Hypotheses only; none may feed `retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of
any ticker. Tables: `python3 retro/generators/dte/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The stock went from $66.67 on 2014-01-10 to $109.46 on 2017-12-29, and every one of the 208 dates had a positive two-year total return
(+10.0% to +57.7%), with drawdowns within two years of -9% to -19%. 2014 dates earned +17% to +40% and all beat SPY; 2015 dates +14% to
+58%, most clearing the 15%/yr hurdle; 2016 dates +10% to +45%, only 8 of 52 beating SPY; 2017 dates +14% to +31%, none clearing the hurdle
and 35 of 52 beating SPY over two years (none over three). Calls held on 89 of 208: CHEAP 20 of 20, FAIR 12 of 43, RICH 57 of 145. The
two-year landing was BULL on 127 dates, XBULL 51, BASE 28, BEAR 2.

## Observations (hypotheses)

1. **The CHEAP calls held on all 20** (+17% to +56%, 11 cleared the hurdle, 19 beat SPY), but they rest on mechanics, not on a cheap
   multiple: the 13 of 2014 on BASE's +56.1%/yr from Q1 2014's +56.2% revenue (Energy Trading's gross revenue, which moves with gas prices
   and volumes, not with earnings), the three of March 2015 on Q4 2014's +21.5%, and the four of late 2015 on FY14's $5.10, which carries
   $102M of favourable marks. Hypothesis: a revenue-growth BASE on a company with a large trading book passes commodity price swings into
   the growth input; a "right" call for the wrong reason.
2. **RICH failed in 2014-2015 (3 of 46 held: +14% to +58%) and held in 2016 (39 of 47)**, plausibly the sector more than the stock
   (DTE beat SPY on every 2014 date and on 8 of 52 in 2016). The RICH dates sit on the last full year's GAAP EPS (122 of 145), FY13's $3.76 and
   FY15's $4.05 at 20-24x, against a 15x own-history median; as in 2012 and in the AEP and D findings, RICH on a utility at those
   multiples was not a sell over two years.
3. **The batch's own call, the mark read as recurring, moved few classes (19) but many tiers (82)**, and in the direction that a GAAP
   year swelled or dented by marks swings the anchor: FY14's $5.10 (marks +$102M) made 2015 look cheaper than FY13's $3.76 (marks -$55M)
   made 2014. Hypothesis: for a utility with a trading arm, a GAAP anchor that includes the trading marks is noisier than the company's
   operating figure; the method's line (one-offs only) traded that noise for consistency with D, AEP and PEG. Not to be folded back.
4. **FAIR held on only 12 of 43**: FAIR expects a return within 15pp of SPY, and DTE beat SPY by more than that on most 2014-2015 FAIR dates.
5. **The guide-midpoint dates (42) behaved like the rest**: CHEAP 3 of 3, FAIR 7 of 21, RICH 13 of 23 held; no sign that the Q1 cut-off
   for the ranges either helped or hurt.
6. Profile drift: today's profile reads DTE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no theme on the watch
   list. Nothing of it enters a model.

## Tables

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2014-01-10 to 2014-10-17) | 23 | +30.7% | +24.4% to +40.1% | 8 | 23 | +14.8% | 4 |
| class FAIR, legacy tier ACCUMULATE (2014-03-07 to 2014-03-07) | 1 | +30.4% | +30.4% to +30.4% | 0 | 1 | +13.8% | 0 |
| class RICH, legacy tier AVOID (2014-04-17 to 2014-12-26) | 14 | +23.3% | +17.1% to +26.8% | 0 | 14 | +10.5% | 0 |
| class CHEAP, legacy tier BUY (2014-04-25 to 2014-07-18) | 13 | +28.3% | +17.2% to +39.7% | 4 | 13 | +7.9% | 13 |
| FY13E $4.05 (2014-01-10 to 2014-02-07) | 5 | +32.7% | +25.9% to +35.5% | 3 | 5 | +20.6% | 0 |
| FY14E $4.30 (2014-02-14 to 2014-04-17) | 10 | +28.9% | +23.6% to +32.2% | 1 | 10 | +11.4% | 2 |
| FY14E $3.76 (2014-04-25 to 2014-12-26) | 36 | +26.8% | +17.1% to +40.1% | 8 | 36 | +10.7% | 15 |
| latest print Q3 2013 (2014-01-10 to 2014-02-07) | 5 | +32.7% | +25.9% to +35.5% | 3 | 5 | +20.6% | 0 |
| latest print Q4 2013 (2014-02-14 to 2014-04-17) | 10 | +28.9% | +23.6% to +32.2% | 1 | 10 | +11.4% | 2 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | +28.3% | +17.2% to +39.7% | 4 | 13 | +7.9% | 13 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +31.1% | +24.6% to +40.1% | 4 | 13 | +14.8% | 2 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +21.6% | +17.1% to +26.4% | 0 | 10 | +10.5% | 0 |
3y (51 dates with one): 25 of 51 cleared, 50 beat SPY; range +31.4% to +63.7%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-02-06) | 6 | +19.6% | +13.9% to +22.0% | 0 | 3 | +5.2% | 3 |
| class FAIR, legacy tier ACCUMULATE (2015-02-13 to 2015-12-31) | 14 | +42.9% | +25.0% to +51.5% | 9 | 14 | +27.1% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2015-03-06 to 2015-12-18) | 5 | +48.4% | +34.6% to +56.1% | 5 | 5 | +31.1% | 5 |
| class CHEAP, legacy tier BUY (2015-03-13 to 2015-03-13) | 1 | +36.1% | +36.1% to +36.1% | 1 | 1 | +21.6% | 1 |
| class RICH, legacy tier ACCUMULATE (2015-04-24 to 2015-10-09) | 12 | +41.7% | +33.4% to +50.1% | 12 | 12 | +23.8% | 0 |
| class RICH, legacy tier BUY (2015-05-08 to 2015-09-11) | 12 | +54.2% | +39.5% to +57.7% | 12 | 12 | +30.2% | 0 |
| class RICH, legacy tier WATCHLIST (2015-08-14 to 2015-10-16) | 2 | +39.0% | +37.7% to +39.0% | 2 | 2 | +23.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-10-23 to 2015-10-23) | 1 | +43.2% | +43.2% to +43.2% | 1 | 1 | +24.1% | 0 |
| FY14E $3.76 (2015-01-02 to 2015-02-06) | 6 | +19.6% | +13.9% to +22.0% | 0 | 3 | +5.2% | 3 |
| FY15E $4.60 (2015-02-13 to 2015-04-17) | 10 | +33.6% | +25.0% to +37.2% | 5 | 10 | +16.8% | 8 |
| FY15E $5.10 (2015-04-24 to 2015-12-31) | 37 | +45.0% | +33.4% to +57.7% | 37 | 37 | +28.6% | 6 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +19.6% | +13.9% to +22.0% | 0 | 3 | +5.2% | 3 |
| latest print Q4 2014 (2015-02-13 to 2015-04-17) | 10 | +33.6% | +25.0% to +37.2% | 5 | 10 | +16.8% | 8 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +44.8% | +33.4% to +55.1% | 13 | 13 | +27.9% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +41.7% | +37.7% to +57.7% | 13 | 13 | +27.0% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +48.4% | +42.9% to +56.1% | 11 | 11 | +31.2% | 6 |
3y (53 dates with one): 13 of 53 cleared, 42 beat SPY; range +24.9% to +65.5%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2016-01-08 to 2016-01-08) | 1 | +44.7% | +44.7% to +44.7% | 1 | 0 | +36.3% | 1 |
| class FAIR, legacy tier ACCUMULATE (2016-01-15 to 2016-01-22) | 2 | +37.0% | +35.0% to +37.0% | 2 | 0 | +32.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-01-29 to 2016-02-05) | 2 | +30.3% | +25.4% to +30.3% | 0 | 0 | +26.0% | 0 |
| class RICH, legacy tier AVOID (2016-02-11 to 2016-12-30) | 47 | +23.8% | +10.0% to +38.0% | 3 | 8 | +15.0% | 39 |
| FY15E $5.10 (2016-01-08 to 2016-02-05) | 5 | +35.0% | +25.4% to +44.7% | 3 | 0 | +31.6% | 1 |
| FY16E $4.92 (2016-02-11 to 2016-04-22) | 11 | +24.3% | +20.3% to +31.8% | 0 | 0 | +21.8% | 11 |
| FY16E $4.05 (2016-04-27 to 2016-12-30) | 36 | +23.8% | +10.0% to +38.0% | 3 | 8 | +13.8% | 28 |
| latest print Q3 2015 (2016-01-08 to 2016-02-05) | 5 | +35.0% | +25.4% to +44.7% | 3 | 0 | +31.6% | 1 |
| latest print Q4 2015 (2016-02-11 to 2016-04-22) | 11 | +24.3% | +20.3% to +31.8% | 0 | 0 | +21.8% | 11 |
| latest print Q1 2016 (2016-04-27 to 2016-07-22) | 13 | +15.6% | +10.0% to +28.3% | 0 | 0 | +13.8% | 13 |
| latest print Q2 2016 (2016-07-27 to 2016-10-21) | 13 | +27.1% | +18.6% to +31.5% | 0 | 0 | +13.8% | 13 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +29.7% | +18.8% to +38.0% | 3 | 8 | +13.7% | 2 |
3y (52 dates with one): 12 of 52 cleared, 34 beat SPY; range +39.5% to +57.0%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +25.3% | +13.7% to +31.2% | 0 | 35 | +9.3% | 15 |
| FY16E $4.05 (2017-01-06 to 2017-02-03) | 5 | +21.9% | +18.3% to +25.6% | 0 | 4 | +9.3% | 0 |
| FY17E $5.30 (2017-02-10 to 2017-04-21) | 11 | +29.1% | +25.3% to +29.9% | 0 | 9 | +8.3% | 2 |
| FY17E $4.83 (2017-04-27 to 2017-12-29) | 36 | +24.7% | +13.7% to +31.2% | 0 | 22 | +10.1% | 13 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +21.9% | +18.3% to +25.6% | 0 | 4 | +9.3% | 0 |
| latest print Q4 2016 (2017-02-10 to 2017-04-21) | 11 | +29.1% | +25.3% to +29.9% | 0 | 9 | +8.3% | 2 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +26.2% | +19.5% to +31.2% | 0 | 11 | +7.5% | 2 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +24.7% | +20.0% to +30.2% | 0 | 9 | +10.1% | 3 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +16.8% | +13.7% to +26.3% | 0 | 2 | +10.5% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.6% to +48.2%

# DTE 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE 2018-2021"). Hypotheses only; none may feed `retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of
any ticker. Tables: `python3 retro/generators/dte/findings_tables.py 2018,2019,2020,2021`. The outcomes take Yahoo's adjusted series
through the DT Midstream spin-off (its 1175:1000 factor read as a split, so a holder keeps the distributed value), the generic outcome rule.

## What happened, in one paragraph

The stock went from $106.20 on 2018-01-05 to $131.27 on 2021-06-25, $111.74 after the spin-off on 2021-07-02, and $119.54 on 2021-12-31.
Two-year total returns: 2018 dates -16% to +40% (most +9% to +16%), 2019 +3% to +21% (none beat SPY), 2020 +8% to +92% (the March 2020
dates highest), 2021 -10% to +26% (the post-Q1 2021 dates -10% to +8%). Within two years the drawdown reached -43% for every 2019 date (the
March 2020 low). Calls held on 120 of 209: RICH 94 of 151, FAIR 18 of 18, CHEAP 8 of 40. The two-year landing was BULL on 104 dates, BASE
71, BEAR 28, XBULL 6.

## Observations (hypotheses)

1. **The 36 CHEAP dates of 2021 failed (4 held; -10% to +8%, none cleared the hurdle, 4 beat SPY).** They rest on two mechanics, not on a
   cheap multiple: BASE's +25% from Q1 and Q2 2021's revenue growth (Energy Trading's gross revenue, the 2014 finding again) and, from
   2021-07-02, an ex-DT Midstream price against FY20's $7.08 with DT Midstream in it (the split reading moved 16 of them to FAIR before any
   outcome). Hypothesis: a distribution record that keeps the spun business in the EPS history until a 10-K restates it makes the months
   after a large spin-off look cheap; the history rule (no pro forma) is what the method chose, consistently with IBM, HON and OKE. Not to be
   folded back.
2. **The four CHEAP dates of March-April 2020 held (+62% to +92%)**: the March 2020 drop priced DTE at 12.6-14.8x the FY20E guide midpoint
   against a 17x own median; the one case in the range where the class came from the multiple alone.
3. **RICH held on all 52 dates of 2019 (+3% to +21%, none beat SPY or cleared the hurdle)**, then failed on most of 2020 (13 of 47 held:
   the dates after the March low earned +8% to +65%). RICH sat at 17-20x the last full year's GAAP EPS against a 15-17x median; as in
   2014-2015, RICH on a utility at those multiples was no sell when rates fell.
4. **FAIR held on all 18** (2018 and April 2020), each within 15pp of SPY.
5. **The batch's own carried call, the mark read as recurring (35 classes), and the Q1 cut-off for the ranges (26)** both act mostly in 2021:
   with every range a field, the post-spin $5.62-5.98 ranges (DTE without DT Midstream) would have anchored the multiple instead of FY20's
   $7.08, which moves 20 of the 36 CHEAP dates of 2021 (19 to FAIR, 1 to RICH). Hypothesis: for a series with a spin-off inside it, a guide on the
   remaining business is closer to the price than the history is.
6. Profile drift: today's profile reads DTE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no theme on the watch
   list. Nothing of it enters a model.

## Tables


## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 36 | +13.3% | -11.4% to +39.6% | 6 | 10 | +6.6% | 26 |
| class FAIR, legacy tier AVOID (2018-03-02 to 2018-03-23) | 3 | +9.4% | -16.5% to +23.1% | 0 | 2 | +26.8% | 3 |
| class FAIR, legacy tier WATCHLIST (2018-04-26 to 2018-07-20) | 10 | +9.4% | +3.6% to +14.8% | 0 | 0 | +18.3% | 10 |
| class FAIR, legacy tier ACCUMULATE (2018-05-18 to 2018-06-15) | 3 | +17.2% | +10.9% to +28.9% | 0 | 2 | +24.7% | 3 |
| FY17E $4.83 (2018-01-05 to 2018-02-09) | 6 | +35.6% | +28.5% to +39.6% | 4 | 6 | +22.5% | 0 |
| FY18E $5.78 (2018-02-16 to 2018-04-20) | 10 | +9.4% | -16.5% to +36.0% | 2 | 6 | +22.1% | 6 |
| FY18E $6.32 (2018-04-26 to 2018-12-28) | 36 | +12.0% | +3.6% to +28.9% | 0 | 2 | +6.6% | 36 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +35.6% | +28.5% to +39.6% | 4 | 6 | +22.5% | 0 |
| latest print Q4 2017 (2018-02-16 to 2018-04-20) | 10 | +9.4% | -16.5% to +36.0% | 2 | 6 | +22.1% | 6 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | +9.7% | +3.6% to +28.9% | 0 | 2 | +19.4% | 13 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +12.3% | +9.2% to +16.8% | 0 | 0 | +5.1% | 13 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | +15.6% | +10.3% to +20.2% | 0 | 0 | -0.8% | 10 |
3y (52 dates with one): 2 of 52 cleared, 0 beat SPY; range +16.4% to +53.9%
1y range 5.2 37.3 excess 2y -46.8 14.9
drawdown -43.1 -10.4

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +13.7% | +3.4% to +20.9% | 0 | 0 | -1.5% | 52 |
| FY18E $6.32 (2019-01-04 to 2019-02-01) | 5 | +15.2% | +8.7% to +16.4% | 0 | 0 | +1.8% | 5 |
| FY19E $6.15 (2019-02-08 to 2019-04-18) | 11 | +8.8% | +3.4% to +20.8% | 0 | 0 | -6.9% | 11 |
| FY19E $6.17 (2019-04-25 to 2019-12-27) | 36 | +13.8% | +6.1% to +20.9% | 0 | 0 | -1.1% | 36 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +15.2% | +8.7% to +16.4% | 0 | 0 | +1.8% | 5 |
| latest print Q4 2018 (2019-02-08 to 2019-04-18) | 11 | +8.8% | +3.4% to +20.8% | 0 | 0 | -6.9% | 11 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +13.5% | +6.6% to +20.9% | 0 | 0 | -4.4% | 13 |
| latest print Q2 2019 (2019-07-25 to 2019-10-25) | 14 | +13.7% | +6.1% to +17.3% | 0 | 0 | -0.6% | 14 |
| latest print Q3 2019 (2019-10-29 to 2019-12-27) | 9 | +13.9% | +11.5% to +16.4% | 0 | 0 | +5.8% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +5.7% to +40.8%
1y range -30.4 21.9 excess 2y -47.6 -27.0
drawdown -43.1 -43.1

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 41 | +23.4% | +7.6% to +54.4% | 19 | 25 | +21.1% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-13 to 2020-03-27) | 2 | +65.0% | +62.3% to +65.0% | 2 | 1 | +42.2% | 2 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-04-03) | 2 | +91.5% | +88.5% to +91.5% | 2 | 1 | +65.7% | 2 |
| class FAIR, legacy tier WATCHLIST (2020-04-17 to 2020-04-24) | 2 | +64.1% | +60.1% to +64.1% | 2 | 2 | +35.5% | 2 |
| class RICH, legacy tier WATCHLIST (2020-05-08 to 2020-06-26) | 6 | +56.3% | +39.1% to +65.2% | 6 | 6 | +37.7% | 0 |
| FY19E $6.17 (2020-01-03 to 2020-01-31) | 5 | +12.8% | +9.7% to +15.9% | 0 | 0 | +1.6% | 5 |
| FY20E $6.61 (2020-02-06 to 2020-04-24) | 12 | +60.1% | +7.9% to +91.5% | 9 | 4 | +31.5% | 9 |
| FY20E $6.31 (2020-04-29 to 2020-12-31) | 36 | +39.1% | +7.6% to +65.2% | 22 | 31 | +23.0% | 5 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +12.8% | +9.7% to +15.9% | 0 | 0 | +1.6% | 5 |
| latest print Q4 2019 (2020-02-06 to 2020-04-24) | 12 | +60.1% | +7.9% to +91.5% | 9 | 4 | +31.5% | 9 |
| latest print Q1 2020 (2020-04-29 to 2020-07-24) | 13 | +46.7% | +34.2% to +65.2% | 13 | 13 | +32.5% | 0 |
| latest print Q2 2020 (2020-07-29 to 2020-10-23) | 13 | +36.7% | +7.6% to +45.3% | 9 | 12 | +22.3% | 1 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | +16.2% | +9.1% to +23.4% | 0 | 6 | +17.2% | 4 |
3y (53 dates with one): 2 of 53 cleared, 0 beat SPY; range -2.4% to +68.7%
1y range -7.9 61.6 excess 2y -36.7 23.5
drawdown -43.1 -12.9

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-04-23) | 15 | +11.2% | +0.4% to +25.9% | 0 | 11 | +17.3% | 3 |
| class RICH, legacy tier WATCHLIST (2021-02-26 to 2021-02-26) | 1 | +19.9% | +19.9% to +19.9% | 0 | 1 | +23.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-04-28 to 2021-06-25) | 4 | +4.9% | -0.7% to +8.1% | 0 | 2 | +4.3% | 2 |
| class CHEAP, legacy tier WATCHLIST (2021-05-07 to 2021-06-11) | 5 | -0.0% | -3.3% to +0.5% | 0 | 0 | -1.1% | 0 |
| class CHEAP, legacy tier BUY (2021-07-02 to 2021-12-31) | 27 | -1.5% | -10.3% to +5.1% | 0 | 2 | -3.6% | 2 |
| FY20E $6.31 (2021-01-08 to 2021-02-12) | 6 | +19.0% | +15.8% to +25.9% | 0 | 6 | +19.9% | 0 |
| FY21E $7.07 (2021-02-19 to 2021-04-23) | 10 | +3.3% | +0.4% to +19.9% | 0 | 6 | +10.5% | 3 |
| FY21E $7.08 (2021-04-28 to 2021-12-31) | 36 | -0.2% | -10.3% to +8.1% | 0 | 4 | -1.8% | 4 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +19.0% | +15.8% to +25.9% | 0 | 6 | +19.9% | 0 |
| latest print Q4 2020 (2021-02-19 to 2021-04-23) | 10 | +3.3% | +0.4% to +19.9% | 0 | 6 | +10.5% | 3 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +1.4% | -3.3% to +8.1% | 0 | 2 | +0.4% | 2 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | -7.1% | -10.3% to +2.6% | 0 | 1 | -3.9% | 1 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | -0.2% | -8.9% to +3.2% | 0 | 1 | -3.7% | 1 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.5% to +25.5%
1y range -6.1 25.4 excess 2y -11.7 20.9
drawdown -32.3 -26.0

# DTE 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 258 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE 2022-2026"). Hypotheses only; none may feed `retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of
any ticker. Tables: `python3 retro/generators/dte/findings_tables.py 2022,2023,2024,2025,2026`. On 2026-12-17 the dates to 2024-12-13 (154)
have a two-year horizon; the 104 from 2024-12-20 have none yet and are left out of the tables (their one-year returns are summarized
below where they exist).

## What happened, in one paragraph

The stock went from $119.69 on 2022-01-07 to $117.53 on 2022-12-30, $95.16 on 2023-10-06 (the low of the built dates, after the Q3 2023
storms), $110.26 on 2023-12-29, $121.35 on 2024-12-27, $129.05 on 2025-12-26 and $132.18 on 2026-12-11. Two-year total returns: 2022 dates
-17% to +28% (none cleared the 15%/yr hurdle or beat SPY), 2023 +7% to +58% (23 cleared the hurdle, none beat SPY), 2024 +2% to +49% (25
cleared, 13 beat SPY, all of them February to July 2024). Within two years the drawdown reached -22% to -32% for every 2022 date. Calls held
on 69 of 154: FAIR 35 of 55, RICH 31 of 50, CHEAP 3 of 49. The two-year landing was BULL on 70 dates, BASE 66, BEAR 18. One-year returns of
the 2025 dates with one (to 2025-12-12): CHEAP 23 dates, median +10.5% (4 beat SPY); FAIR 21, +3.0% (1); RICH 6, +12.9% (0).

## Observations (hypotheses)

1. **The 35 CHEAP dates of 2022 failed (0 held; -17% to +28% over two years, none beat SPY).** They are not cheap multiples: from the Q1
   2022 print the anchor is FY21's $4.10 from continuing operations (25-33x), and the class comes from BASE, the latest quarter's revenue
   growth with Energy Trading's gross revenue in it (+20.6% to +63.0% through 2022). The 2014 and 2021 batches found the same mechanism.
   Hypothesis: for a utility with a gross-revenue trading arm, BASE read from total revenue growth is noise; operating revenue of the
   utilities, or no BASE from revenue at all, would be the test (on other tickers or periods, never folded back here).
2. **RICH on FY21's $4.10 held (13 of 13, Q1 2022 print, -10% to +2%)**, and RICH in 2023 on FY22's $5.52 split: AVOID held on 16 of 22,
   WATCHLIST on 0 of 10 (August-November 2023, +36% to +50% from the $95-105 low). The anchor after the spin-off is low (2021 carries the DT
   Midstream separation's debt retirement premiums, $286M after tax) and the stock re-rated from the October 2023 low.
3. **The guide-midpoint dates of February to April 2024 (FY24E $6.69, 15.6-16.9x) cleared the hurdle on all 11 and beat SPY on 9**, and
   FAIR with ACCUMULATE held on all 18 of February to July 2024 (+36% to +48%). As in March 2020, the stretch where the class came from the
   multiple on a usable guide, not from BASE, is the one where the cheaper reading paid.
4. **The batch's largest call, the FY2021 10-K's continuing-operations restatement (114 classes with DT Midstream kept instead), moves
   mostly FAIR to RICH from 2022-08-12**: with 2019-2021 at $6.31, $7.08 and $4.67, the window holds higher EPS, so more dates read RICH.
   With 2023-2024's rally, RICH would have failed on more of them; the rule chosen (each year from the latest filing) is the one the method
   has, not tuned. Not to be folded back.
5. **FY2023's mark-to-market gain ($231M after tax in GAAP $6.76; 46 classes at the operating $5.73)** anchors 2024-04-26 to 2025-02-07: FAIR on
   most of those dates, two-year returns +2% to +48%. The carried 2014 reading (the mark as recurring) neither helped nor hurt clearly here.
6. Profile drift: today's profile reads DTE as DURABLE, risk 1 ("Regulated Michigan utility; data-center ..."); on these dates the filings gave
   DURABLE, risk 2 and no theme on the watch list (data centers only as load). Nothing of it enters a model.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-10-21) | 21 | -3.7% | -17.0% to +27.7% | 0 | 0 | -12.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-01-28 to 2022-12-30) | 14 | +11.7% | -7.6% to +18.4% | 0 | 0 | -0.4% | 0 |
| class RICH, legacy tier AVOID (2022-04-29 to 2022-07-22) | 13 | -5.7% | -10.2% to +2.4% | 0 | 0 | -16.7% | 13 |
| class FAIR, legacy tier ACCUMULATE (2022-08-12 to 2022-09-09) | 4 | -2.3% | -4.9% to -0.6% | 0 | 0 | -19.2% | 0 |
| FY21E $7.08 (2022-01-07 to 2022-02-04) | 5 | -5.4% | -7.6% to -1.3% | 0 | 0 | -9.6% | 0 |
| FY22E $5.90 (2022-02-11 to 2022-04-22) | 11 | -8.3% | -17.0% to -3.4% | 0 | 0 | -16.3% | 0 |
| FY22E $4.10 (2022-04-29 to 2022-12-30) | 36 | +1.2% | -10.2% to +27.7% | 0 | 0 | -13.1% | 13 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | -5.4% | -7.6% to -1.3% | 0 | 0 | -9.6% | 0 |
| latest print Q4 2021 (2022-02-11 to 2022-04-22) | 11 | -8.3% | -17.0% to -3.4% | 0 | 0 | -16.3% | 0 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | -5.7% | -10.2% to +2.4% | 0 | 0 | -16.7% | 13 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +1.2% | -4.9% to +27.7% | 0 | 0 | -16.5% | 0 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +12.0% | +8.2% to +18.4% | 0 | 0 | -0.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.4% to +47.3%
1y range -21.5 2.8 excess 2y -56.1 -4.5
drawdown -32.3 -22.0

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2023-01-06 to 2023-10-06) | 5 | +34.3% | +6.9% to +57.8% | 4 | 0 | +12.7% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-13 to 2023-02-17) | 6 | +15.5% | +7.1% to +18.9% | 0 | 0 | +2.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-02-24 to 2023-10-27) | 9 | +31.0% | +22.9% to +57.0% | 3 | 0 | +8.7% | 6 |
| class RICH, legacy tier AVOID (2023-04-28 to 2023-12-29) | 22 | +27.9% | +24.0% to +38.2% | 6 | 0 | +14.9% | 16 |
| class RICH, legacy tier WATCHLIST (2023-08-18 to 2023-11-24) | 10 | +41.0% | +36.1% to +50.4% | 10 | 0 | +26.9% | 0 |
| FY22E $4.10 (2023-01-06 to 2023-02-17) | 7 | +14.3% | +6.9% to +18.9% | 0 | 0 | +2.3% | 0 |
| FY23E $6.25 (2023-02-24 to 2023-04-21) | 9 | +31.0% | +22.9% to +35.2% | 3 | 0 | +8.7% | 7 |
| FY23E $5.52 (2023-04-28 to 2023-12-29) | 36 | +35.7% | +24.0% to +57.8% | 20 | 0 | +21.8% | 19 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +14.3% | +6.9% to +18.9% | 0 | 0 | +2.3% | 0 |
| latest print Q4 2022 (2023-02-24 to 2023-04-21) | 9 | +31.0% | +22.9% to +35.2% | 3 | 0 | +8.7% | 7 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +27.8% | +24.0% to +35.7% | 3 | 0 | +12.6% | 10 |
| latest print Q2 2023 (2023-07-28 to 2023-10-27) | 14 | +39.8% | +28.2% to +57.8% | 13 | 0 | +26.5% | 4 |
| latest print Q3 2023 (2023-11-02 to 2023-12-29) | 9 | +31.0% | +24.9% to +49.7% | 4 | 0 | +23.0% | 5 |
3y (50 dates with one): 2 of 52 cleared, 0 beat SPY; range +19.3% to +54.3%
1y range -5.4 37.7 excess 2y -50.0 -1.8
drawdown -22.0 -10.0

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-01-12) | 2 | +27.6% | +24.2% to +27.6% | 0 | 0 | +23.1% | 2 |
| class RICH, legacy tier WATCHLIST (2024-01-19 to 2024-02-02) | 3 | +37.9% | +34.7% to +39.1% | 3 | 0 | +28.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-02-09 to 2024-07-26) | 3 | +37.6% | +34.0% to +49.1% | 3 | 1 | +29.3% | 3 |
| class FAIR, legacy tier ACCUMULATE (2024-02-16 to 2024-07-12) | 18 | +42.1% | +36.4% to +48.4% | 18 | 12 | +25.6% | 18 |
| class FAIR, legacy tier WATCHLIST (2024-05-10 to 2024-12-13) | 19 | +16.4% | +2.4% to +35.3% | 1 | 0 | +12.7% | 7 |
| class CHEAP, legacy tier WATCHLIST (2024-08-02 to 2024-11-08) | 5 | +22.3% | +17.7% to +24.0% | 0 | 0 | +15.7% | 0 |
| FY23E $5.52 (2024-01-05 to 2024-02-02) | 5 | +34.7% | +24.2% to +39.1% | 3 | 0 | +28.3% | 2 |
| FY24E $6.69 (2024-02-09 to 2024-04-19) | 11 | +42.4% | +36.6% to +49.1% | 11 | 9 | +25.6% | 11 |
| FY24E $6.76 (2024-04-26 to 2024-12-13) | 34 | +22.8% | +2.4% to +48.4% | 11 | 4 | +16.0% | 17 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | +34.7% | +24.2% to +39.1% | 3 | 0 | +28.3% | 2 |
| latest print Q4 2023 (2024-02-09 to 2024-04-19) | 11 | +42.4% | +36.6% to +49.1% | 11 | 9 | +25.6% | 11 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | +39.0% | +27.4% to +48.4% | 10 | 4 | +22.7% | 11 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | +15.8% | +2.4% to +34.0% | 1 | 0 | +12.7% | 1 |
| latest print Q3 2024 (2024-10-25 to 2024-12-13) | 8 | +19.1% | +11.3% to +23.9% | 0 | 0 | +14.8% | 5 |
3y: none yet
1y range 10.6 29.8 excess 2y -35.2 14.4
drawdown -21.8 -10.9
