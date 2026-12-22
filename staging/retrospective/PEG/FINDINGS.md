# PEG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PEG"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PEG.json`, `retro/build_peg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/peg/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock traded at $91-100 before the 2008-02-05 split ($45-50 after it), fell to $24.99 on 2008-10-10 and $24.57 on 2009-03-06
(7.9x the FY2009 operating guide) and ended 2009 at $33.25. All but one of the 40 dates to 2008-10-03 lost money over two years (-31% to
+10%), and only 6 of them beat SPY; from the October 2008 crash on, two-year returns were positive on every date (+7.8% to +44.8% for
2008's last 12 dates, +1.7% to +41.2% in 2009), but only 4 of the 65 dates from 2008-10-10 cleared the 15%/yr hurdle and only 5 beat
SPY's rebound.
Three-year returns cleared the hurdle on no date. Calls held on 52 of 105 dates (36 of 52 in 2008, 16 of 53 in 2009).

## Observations (hypotheses)

1. **The RICH calls held** (21 of 22, -12% to -31% over two years, 1 beat SPY): January 2008 at 17-19x the FY2007 guide (82nd-94th
   percentile of the stock's own 1998-2007 range) and May-August 2008 at 13.4-15.9x, when BASE fell to Q1 2008's +8.4% and Q2 2008's
   -5.4% revenue growth. The merchant generator's earnings were at a peak (2007 operating EPS +57%), and the market de-rated it with power
   prices; the multiple and the BASE growth input both pointed the right way here.
2. **The FAIR calls of February-April and September 2008 also lost money** (median -22%, -30% to +10%, held 13 of 16): FAIR against a 13.2x median was
   still too expensive for the 2008 crash.
3. **CHEAP in 2008-2009 rarely cleared the 15%/yr hurdle** (2 of 14 in 2008, 2 of 28 in 2009; 2-year returns -20% to +45%): the four
   that cleared were the troughs (2008-10-10, 2008-10-17, 2009-03-06 and 2009-03-13). A merchant-heavy utility at 8-10x a guide that was then met did not rerate
   fast enough for a 15% hurdle; SPY's 2009 rebound beat it on every 2009 CHEAP date but three.
4. **The guide-basis call (FY2009's range giving no field from the Q1 2009 release) looks right in hindsight** on these labels: the 35
   dates that took FY08's $2.92 returned +1.7% to +23.2% over two years (median +11.1%, none cleared the hurdle); the sensitivity that
   reads the guide would have moved 19 of them to CHEAP. Hypothesis: an operating guide that starts to exclude recurring marks is a
   lower-quality anchor, as the D and ETR readings assume.
5. **The Q2 2009 EPS signal at XBULL (+290.6% over the lease-reserve quarter) produced 10 CHEAP dates that mostly failed** (3 of 10 held,
   +5% to +22%): growth over a year-ago quarter depressed by a listed one-off is a misleading signal once the EPS basis switches to GAAP.
   Hypothesis for the live model: measure EPS growth on the same one-off-free basis in both quarters where the company prints it.
6. **2002's GAAP year (BEAR -47.3%/yr on every date)** kept the bear case far below the price: the scenario landings at two years were
   BASE 93 and BEAR 12 of 105, never BULL; the defined bear ($8-15 a share) was never approached (the trough was $24.57).
7. Profile drift: today's profile reads PSEG as DURABLE, risk 1 (a regulated New Jersey utility plus nuclear); on these dates the filings
   gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-08-29) | 22 | -21.2% | -30.6% to -11.7% | 0 | 1 | -28.9% | 21 |
| class FAIR, legacy tier WATCHLIST (2008-02-05 to 2008-10-03) | 15 | -22.0% | -29.7% to +9.8% | 0 | 5 | -28.0% | 12 |
| class FAIR, legacy tier AVOID (2008-02-15 to 2008-02-15) | 1 | -30.0% | -30.0% to -30.0% | 0 | 0 | -33.8% | 1 |
| class CHEAP, legacy tier WATCHLIST (2008-03-20 to 2008-03-20) | 1 | -18.5% | -18.5% to -18.5% | 0 | 0 | -23.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-28 to 2008-12-12) | 6 | +15.0% | -19.8% to +24.4% | 0 | 0 | +8.1% | 0 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 7 | +20.4% | +19.5% to +44.8% | 2 | 2 | +12.2% | 2 |
| FY07E $5.3 (the Q3 2007 release's $5.15-5.45) (2008-01-04 to 2008-02-01) | 5 | -25.9% | -30.6% to -25.0% | 0 | 0 | -35.2% | 5 |
| FY08E $2.925 (the Q4 2007 release's $2.80-3.05) (2008-02-05 to 2008-05-02) | 13 | -24.8% | -30.0% to -18.5% | 0 | 0 | -29.1% | 8 |
| FY08E $2.925 (the Q1 2008 release's $2.80-3.05) (2008-05-08 to 2008-08-01) | 13 | -21.2% | -26.3% to -11.7% | 0 | 0 | -28.9% | 13 |
| FY08E $2.925 (the Q2 2008 release's $2.80-3.05) (2008-08-05 to 2008-10-31) | 13 | -3.1% | -15.1% to +44.8% | 2 | 8 | -11.4% | 10 |
| FY08E $2.925 (the Q3 2008 release's $2.80-3.05) (2008-11-04 to 2008-12-26) | 8 | +19.6% | +7.8% to +21.8% | 0 | 0 | +10.9% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -25.9% | -30.6% to -25.0% | 0 | 0 | -35.2% | 5 |
| latest print Q4 2007 (2008-02-05 to 2008-05-02) | 13 | -24.8% | -30.0% to -18.5% | 0 | 0 | -29.1% | 8 |
| latest print Q1 2008 (2008-05-08 to 2008-08-01) | 13 | -21.2% | -26.3% to -11.7% | 0 | 0 | -28.9% | 13 |
| latest print Q2 2008 (2008-08-05 to 2008-10-31) | 13 | -3.1% | -15.1% to +44.8% | 2 | 8 | -11.4% | 10 |
| latest print Q3 2008 (2008-11-04 to 2008-12-26) | 8 | +19.6% | +7.8% to +21.8% | 0 | 0 | +10.9% | 0 |
3y (52 dates with one): 0 of 52 cleared, 5 beat SPY; range -28.1% to +47.6%
1y range -42.4 30.7 excess 2y -44.1 8.1
drawdown -53.5 -27.7

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2009-01-02 to 2009-10-23) | 19 | +13.4% | +5.2% to +21.8% | 0 | 3 | +2.8% | 3 |
| class CHEAP, legacy tier BUY (2009-02-20 to 2009-04-24) | 9 | +20.0% | +12.4% to +41.2% | 2 | 0 | +14.0% | 2 |
| class FAIR, legacy tier ACCUMULATE (2009-05-06 to 2009-12-04) | 19 | +11.1% | +1.7% to +23.2% | 0 | 0 | +1.0% | 6 |
| class FAIR, legacy tier WATCHLIST (2009-07-24 to 2009-12-31) | 6 | +4.9% | +1.9% to +7.5% | 0 | 0 | -3.3% | 5 |
| FY08E $2.925 (the Q3 2008 release's $2.80-3.05) (2009-01-02 to 2009-01-30) | 5 | +12.2% | +10.8% to +14.9% | 0 | 0 | +2.4% | 0 |
| FY09E $3.125 (the Q4 2008 release's $3.00-3.25) (2009-02-05 to 2009-05-01) | 13 | +16.6% | +10.0% to +41.2% | 2 | 0 | +10.3% | 2 |
| FY09E $2.92 (last full year, FY08) (2009-05-06 to 2009-12-31) | 35 | +11.1% | +1.7% to +23.2% | 0 | 3 | +0.8% | 14 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +12.2% | +10.8% to +14.9% | 0 | 0 | +2.4% | 0 |
| latest print Q4 2008 (2009-02-05 to 2009-05-01) | 13 | +16.6% | +10.0% to +41.2% | 2 | 0 | +10.3% | 2 |
| latest print Q1 2009 (2009-05-06 to 2009-07-31) | 13 | +9.3% | +4.9% to +16.5% | 0 | 0 | +0.3% | 0 |
| latest print Q2 2009 (2009-08-04 to 2009-10-23) | 12 | +14.9% | +1.7% to +21.8% | 0 | 3 | +2.8% | 4 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +9.9% | +1.9% to +23.2% | 0 | 0 | +2.7% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +2.6% to +39.9%
1y range -2.8 31.1 excess 2y -60.4 4.0
drawdown -27.7 -13.8

landing {'BASE': 93, 'BEAR': 12}

# PEG 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PEG 2010-2013"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PEG.json`, `retro/build_peg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/peg/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The stock traded at $29-35 through 2010-2013 (9.3-14.6x the last full year's EPS) while that EPS fell from $3.14 (2009) to $2.51 (2012)
on lower power prices. Two-year total returns were positive on every date (+0.5% to +55.8%, median +18.2%) but small for the 2010-2011
dates (median +6.7% and +10.4%, none cleared the 15%/yr hurdle, 2 of 104 beat SPY) and large for 2012-2013 (median +28.8% and +31.2%;
45 of 105 cleared the hurdle, 36 beat SPY, almost all from 2013). Calls held on 104 of 209 dates (3 of 52 in 2010, 20 in 2011, 37 in 2012,
44 in 2013). The scenario landings at two years were BASE 163 and BULL 46, never BEAR.

## Observations (hypotheses)

1. **CHEAP in 2010-2011 failed** (0 of 47 held, +0.5% to +23.4%): 9.3-10.8x FY09's and FY10's GAAP EPS against a 13.4x window median,
   while the earnings kept falling (2011 -9.8%, 2012 -9.4%). The ten-year window's median rested on the 2003-2008 merchant-power peak; a
   falling-earnings regime kept the stock at the bottom of that range. Hypothesis: for a merchant generator the own-history median
   overstates the fair multiple when forward power prices are falling.
2. **CHEAP from 2012 held** (41 of 55, +18% to +56%; all 23 of 2013 held, 20 beat SPY), once the history's median had come down to
   11.9-12.9x and the anchor was the lower FY11 and FY12 EPS: the same rule worked once the anchor caught up with the earnings decline.
3. **The RICH calls held** (42 of 52) mostly by lagging: 2011-2012's RICH dates (BASE negative on -15% revenue quarters at 10-12x) returned
   +6% to +34% and none beat SPY; 2013's RICH dates (+22% to +39%) beat SPY on 6 of 23 and cleared the hurdle on 9.
4. **FAIR in 2010** (26 dates, 3 held, +3% to +12%): the stock went nowhere for two years from 10-11x.
5. **The GAAP-from-2009 and no-guide readings** were decided before any outcome and are not re-scored here: with the operating guides
   read as fields 48 classes move (37 CHEAP to FAIR), and 2008 at GAAP moves 79 (42 FAIR to CHEAP); which dates they touch was not
   matched to the outcomes, and neither is a reason to change a rule.
6. **The BEAR case** (-47.3%/yr to February 2012, then -12.9%/yr) was never approached: the two-year landings were BASE 163 and BULL 46,
   and the worst two-year drawdown was -17.1%.
7. Profile drift: today's profile reads PSEG as a regulated utility plus nuclear; on these dates the filings gave DURABLE, risk 2 and no
   live theme in scope. Nothing of it enters a model.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2010-01-08 to 2010-01-15) | 2 | +5.3% | +3.1% to +5.3% | 0 | 0 | -0.9% | 2 |
| class FAIR, legacy tier ACCUMULATE (2010-01-22 to 2010-10-22) | 24 | +7.3% | +3.7% to +11.8% | 0 | 0 | -1.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-05 to 2010-12-31) | 24 | +6.7% | +1.5% to +12.7% | 0 | 0 | +2.9% | 0 |
| class CHEAP, legacy tier BUY (2010-02-26 to 2010-03-26) | 2 | +12.5% | +11.6% to +12.5% | 0 | 0 | +10.1% | 0 |
| FY09E $2.92 (last full year, FY08) (2010-01-08 to 2010-02-12) | 6 | +8.1% | +3.1% to +11.8% | 0 | 0 | +5.5% | 2 |
| FY10E $3.14 (last full year, FY09) (2010-02-19 to 2010-12-31) | 46 | +6.7% | +1.5% to +12.7% | 0 | 0 | -0.4% | 1 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +8.1% | +3.1% to +11.8% | 0 | 0 | +5.5% | 2 |
| latest print Q4 2009 (2010-02-19 to 2010-04-30) | 11 | +8.4% | +4.9% to +12.5% | 0 | 0 | +4.3% | 0 |
| latest print Q1 2010 (2010-05-06 to 2010-07-23) | 12 | +8.5% | +3.7% to +12.7% | 0 | 0 | +0.3% | 1 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +8.0% | +4.3% to +11.8% | 0 | 0 | -3.4% | 0 |
| latest print Q3 2010 (2010-10-28 to 2010-12-31) | 10 | +5.7% | +1.5% to +6.7% | 0 | 0 | -0.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +4.6% to +29.8%
1y range -3.2 17.3 excess 2y -28.7 -10.4
drawdown -17.1 -16.4

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-10-14) | 16 | +7.0% | +0.5% to +23.4% | 0 | 0 | -1.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-02-23 to 2011-07-29) | 19 | +13.5% | +5.3% to +25.2% | 0 | 2 | -0.8% | 10 |
| class FAIR, legacy tier WATCHLIST (2011-05-13 to 2011-05-27) | 3 | +10.4% | +10.1% to +11.7% | 0 | 0 | -4.1% | 1 |
| class CHEAP, legacy tier WATCHLIST (2011-09-16 to 2011-10-28) | 5 | +7.2% | +2.3% to +8.8% | 0 | 0 | -4.1% | 0 |
| class RICH, legacy tier WATCHLIST (2011-11-03 to 2011-11-11) | 2 | +6.8% | +6.6% to +6.8% | 0 | 0 | -3.9% | 2 |
| class RICH, legacy tier ACCUMULATE (2011-11-18 to 2011-12-30) | 7 | +11.2% | +5.7% to +16.2% | 0 | 0 | +1.8% | 7 |
| FY10E $3.14 (last full year, FY09) (2011-01-07 to 2011-02-18) | 7 | +4.4% | +0.5% to +6.7% | 0 | 0 | -3.2% | 0 |
| FY11E $3.07 (last full year, FY10) (2011-02-23 to 2011-12-30) | 45 | +11.0% | +2.3% to +25.2% | 0 | 2 | -0.8% | 20 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | +4.4% | +0.5% to +6.7% | 0 | 0 | -3.2% | 0 |
| latest print Q4 2010 (2011-02-23 to 2011-04-29) | 10 | +18.1% | +8.2% to +25.2% | 0 | 2 | +1.1% | 9 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +11.6% | +5.3% to +18.4% | 0 | 0 | -0.9% | 2 |
| latest print Q2 2011 (2011-08-04 to 2011-10-28) | 13 | +8.3% | +2.3% to +23.4% | 0 | 0 | -1.8% | 0 |
| latest print Q3 2011 (2011-11-03 to 2011-12-30) | 9 | +9.9% | +5.7% to +16.2% | 0 | 0 | +1.5% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +11.9% to +44.8%
1y range -8.0 12.4 excess 2y -46.8 4.6
drawdown -16.4 -14.8

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2012-01-06 to 2012-02-17) | 7 | +19.0% | +8.2% to +20.5% | 0 | 0 | +9.0% | 7 |
| class CHEAP, legacy tier BUY (2012-02-24 to 2012-12-28) | 32 | +34.1% | +18.0% to +53.9% | 18 | 3 | +10.6% | 18 |
| class RICH, legacy tier BUY (2012-08-01 to 2012-10-26) | 13 | +24.3% | +17.2% to +33.8% | 1 | 0 | +11.1% | 12 |
| FY11E $3.07 (last full year, FY10) (2012-01-06 to 2012-02-17) | 7 | +19.0% | +8.2% to +20.5% | 0 | 0 | +9.0% | 7 |
| FY12E $2.77 (last full year, FY11) (2012-02-24 to 2012-12-28) | 45 | +30.4% | +17.2% to +53.9% | 19 | 3 | +10.8% | 30 |
| latest print Q3 2011 (2012-01-06 to 2012-02-17) | 7 | +19.0% | +8.2% to +20.5% | 0 | 0 | +9.0% | 7 |
| latest print Q4 2011 (2012-02-24 to 2012-04-27) | 10 | +34.1% | +26.5% to +40.4% | 5 | 3 | +11.4% | 5 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +28.8% | +18.0% to +34.5% | 4 | 0 | +7.6% | 4 |
| latest print Q2 2012 (2012-08-01 to 2012-10-26) | 13 | +24.3% | +17.2% to +33.8% | 1 | 0 | +11.1% | 12 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +46.4% | +42.3% to +53.9% | 9 | 0 | +23.2% | 9 |
3y (52 dates with one): 8 of 52 cleared, 2 beat SPY; range +32.1% to +58.6%
1y range 1.9 22.9 excess 2y -39.7 3.2
drawdown -16.6 -14.8

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-15) | 7 | +46.3% | +36.0% to +55.8% | 7 | 4 | +24.9% | 7 |
| class RICH, legacy tier WATCHLIST (2013-02-22 to 2013-07-05) | 8 | +35.6% | +30.3% to +38.8% | 5 | 3 | +22.8% | 3 |
| class RICH, legacy tier AVOID (2013-03-15 to 2013-07-26) | 15 | +29.3% | +22.4% to +38.1% | 4 | 3 | +14.7% | 11 |
| class CHEAP, legacy tier WATCHLIST (2013-07-31 to 2013-12-31) | 9 | +30.9% | +25.7% to +37.1% | 3 | 9 | +23.2% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2013-08-16 to 2013-10-04) | 7 | +34.2% | +28.6% to +40.9% | 5 | 7 | +24.9% | 7 |
| class FAIR, legacy tier WATCHLIST (2013-10-25 to 2013-12-06) | 7 | +27.0% | +23.4% to +33.1% | 2 | 7 | +23.6% | 7 |
| FY12E $2.77 (last full year, FY11) (2013-01-04 to 2013-02-15) | 7 | +46.3% | +36.0% to +55.8% | 7 | 4 | +24.9% | 7 |
| FY13E $2.51 (last full year, FY12) (2013-02-22 to 2013-12-31) | 46 | +30.8% | +22.4% to +40.9% | 19 | 29 | +21.8% | 37 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +46.3% | +36.0% to +55.8% | 7 | 4 | +24.9% | 7 |
| latest print Q4 2012 (2013-02-22 to 2013-04-26) | 10 | +30.3% | +22.4% to +38.5% | 3 | 0 | +17.6% | 7 |
| latest print Q1 2013 (2013-05-01 to 2013-07-26) | 13 | +30.8% | +22.7% to +38.8% | 6 | 6 | +20.9% | 7 |
| latest print Q2 2013 (2013-07-31 to 2013-10-25) | 13 | +33.6% | +28.6% to +40.9% | 9 | 13 | +24.3% | 13 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +27.6% | +23.4% to +32.2% | 1 | 10 | +26.8% | 10 |
3y (53 dates with one): 3 of 53 cleared, 51 beat SPY; range +33.4% to +61.9%
1y range 5.8 39.8 excess 2y -16.2 17.7
drawdown -16.6 -16.6
landing {'BASE': 163, 'BULL': 46}

# PEG 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PEG 2014-2017"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PEG.json`, `retro/build_peg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/peg/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The stock rose from $31.78 (January 2014) to $53.07 (2017) while GAAP EPS went $2.45, $2.99, $3.30, then $1.75 on the Hudson and Mercer
retirements. Two-year total returns were positive on every date (+5.6% to +51.4%, median +25.9%); 74 of 208 cleared the 15%/yr hurdle and
113 beat SPY, with the strongest run from the 2017 dates (median +37.9%, 39 of 52 cleared the hurdle, 47 beat SPY). Calls held on 97 of
208 dates (19 of 51 in 2014, 40 of 53 in 2015, 33 of 52 in 2016, 5 of 52 in 2017). The scenario landings at two years were BASE 28, BULL
135 and XBULL 45, never BEAR; the worst two-year drawdown was -16.6%.

## Observations (hypotheses)

1. **RICH on FY16's GAAP $1.75 failed** (45 dates, 5 held; +18.6% to +51.4%, 40 beat SPY): at 24-30x a year depressed by the coal-plant
   retirement charges, against a 12.6x median, the price looked extreme. The derived $2.71 without the listed charges moved no class (still
   16-19x against 12.6x), so the miss is not the one-off reading alone: the window's median itself sat on 2008-2013's low multiples.
2. **The window median lagged a re-rating.** Through 2014-2017 the stock moved from 13x to 15-18x the last full year's EPS while the
   ten-year median stayed 12.5-13.4x; RICH held on 70 of 164 dates overall, but in 2014 only 10 of 34 (none of the RICH dates lost money,
   +7.0% at worst) and in 2017 5 of 45. Hypothesis: as PSE&G's regulated share of earnings rose (the 10-Ks say so), PSEG's own history
   understated the multiple its new mix earned; a peer or sector anchor might have read it differently. Not a reason to change a rule.
3. **RICH in 2015-2016 held by lagging** (55 of 78; 16 beat SPY): BASE was negative on 2015-2016's falling revenue (-8.9% to -17.9% in
   every 2016 print), and the stock returned +11% to +35% while SPY did better.
4. **CHEAP failed** (12 dates, 4 held; +12.2% to +34.2%): the 10 of early 2015 rested on Q4 2014's +19.6% revenue and +377.6% Power
   earnings (MTM gains), and returned +12-21%, clearing the hurdle on none.
5. **FAIR held** (23 of 32; median +28.6%).
6. **The batch's own calls** were decided before any outcome and are not re-scored: FY2016 kept at GAAP (0 classes at the derived figure),
   no guide used (22 classes), GAAP throughout (32), ENERGY_TRANSITION out of scope (untested). Which dates they touch was not matched to
   the outcomes, and none is a reason to change a rule.
7. **The BEAR case** (-9.8%/yr, then FY2016's -47.0%/yr) was never approached: no two-year landing below BASE.
8. Profile drift: today's profile reads PSEG as a regulated utility plus nuclear (DURABLE, risk 1); on these dates the filings gave
   DURABLE, risk 2 and no live theme in scope. Nothing of it enters a model.

## Tables
## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2014-01-10 to 2014-01-17) | 2 | +34.2% | +30.1% to +34.2% | 1 | 2 | +28.7% | 2 |
| class FAIR, legacy tier WATCHLIST (2014-01-24 to 2014-07-25) | 15 | +28.4% | +19.7% to +35.3% | 3 | 15 | +10.6% | 7 |
| class RICH, legacy tier AVOID (2014-02-14 to 2014-12-26) | 34 | +23.0% | +7.0% to +39.7% | 4 | 24 | +11.4% | 10 |
| FY13E $2.51 (last full year, FY12) (2014-01-10 to 2014-02-14) | 6 | +33.0% | +29.5% to +35.3% | 3 | 6 | +23.7% | 2 |
| FY14E $2.45 (last full year, FY13) (2014-02-21 to 2014-12-26) | 45 | +24.1% | +7.0% to +39.7% | 5 | 35 | +10.5% | 17 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +33.0% | +29.5% to +35.3% | 3 | 6 | +23.7% | 2 |
| latest print Q4 2013 (2014-02-21 to 2014-04-25) | 10 | +30.0% | +20.1% to +33.4% | 2 | 10 | +11.3% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | +27.3% | +18.1% to +34.0% | 1 | 13 | +10.0% | 7 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +23.0% | +11.2% to +39.7% | 2 | 11 | +15.2% | 2 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +9.6% | +7.0% to +13.3% | 0 | 1 | +4.4% | 8 |
3y (51 dates with one): 1 of 51 cleared, 24 beat SPY; range +20.2% to +54.5%
1y range -7.2 41.7 excess 2y -3.9 27.5
drawdown -16.6 -16.4

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 27 | +14.9% | +5.6% to +41.8% | 2 | 4 | +3.8% | 23 |
| class CHEAP, legacy tier ACCUMULATE (2015-02-20 to 2015-04-24) | 5 | +14.1% | +12.2% to +16.0% | 0 | 0 | +4.3% | 0 |
| class CHEAP, legacy tier BUY (2015-03-06 to 2015-04-17) | 5 | +17.7% | +15.1% to +20.9% | 0 | 2 | +6.8% | 2 |
| class FAIR, legacy tier WATCHLIST (2015-06-05 to 2015-12-24) | 16 | +28.8% | +15.9% to +50.6% | 7 | 7 | +13.6% | 15 |
| FY14E $2.45 (last full year, FY13) (2015-01-02 to 2015-02-13) | 7 | +12.4% | +5.6% to +19.3% | 0 | 1 | +3.6% | 6 |
| FY15E $2.99 (last full year, FY14) (2015-02-20 to 2015-12-31) | 46 | +19.2% | +8.3% to +50.6% | 9 | 12 | +6.8% | 34 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | +12.4% | +5.6% to +19.3% | 0 | 1 | +3.6% | 6 |
| latest print Q4 2014 (2015-02-20 to 2015-04-24) | 10 | +16.0% | +12.2% to +20.9% | 0 | 2 | +6.0% | 2 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | +12.3% | +8.3% to +19.9% | 0 | 0 | +5.3% | 13 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +20.4% | +14.7% to +28.8% | 0 | 0 | +3.9% | 13 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +41.0% | +28.0% to +50.6% | 9 | 10 | +17.5% | 6 |
3y (53 dates with one): 3 of 53 cleared, 21 beat SPY; range +25.1% to +64.6%
1y range -5.8 21.7 excess 2y -16.2 15.1
drawdown -16.4 -16.4

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-01-08) | 1 | +38.4% | +38.4% to +38.4% | 1 | 0 | +20.1% | 1 |
| class RICH, legacy tier AVOID (2016-01-15 to 2016-12-30) | 35 | +22.5% | +11.4% to +35.0% | 3 | 3 | +8.1% | 30 |
| class RICH, legacy tier WATCHLIST (2016-02-19 to 2016-12-09) | 15 | +37.5% | +22.9% to +44.0% | 13 | 8 | +24.1% | 2 |
| class RICH, legacy tier ACCUMULATE (2016-11-11 to 2016-11-11) | 1 | +44.7% | +44.7% to +44.7% | 1 | 1 | +29.8% | 0 |
| FY15E $2.99 (last full year, FY14) (2016-01-08 to 2016-02-12) | 6 | +33.9% | +21.6% to +38.4% | 3 | 0 | +16.2% | 4 |
| FY16E $3.3 (last full year, FY15) (2016-02-19 to 2016-12-30) | 46 | +25.0% | +11.4% to +44.7% | 15 | 12 | +10.8% | 29 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +33.9% | +21.6% to +38.4% | 3 | 0 | +16.2% | 4 |
| latest print Q4 2015 (2016-02-19 to 2016-04-22) | 10 | +15.4% | +11.4% to +26.1% | 0 | 0 | +5.1% | 10 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +22.5% | +17.6% to +28.8% | 0 | 0 | +6.7% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | +34.2% | +19.3% to +42.5% | 8 | 3 | +19.5% | 6 |
| latest print Q3 2016 (2016-11-01 to 2016-12-30) | 9 | +37.5% | +25.0% to +44.7% | 7 | 9 | +24.1% | 0 |
3y (52 dates with one): 15 of 52 cleared, 25 beat SPY; range +34.7% to +67.2%
1y range -5.1 32.8 excess 2y -28.3 17.4
drawdown -16.4 -12.6

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +37.9% | +18.6% to +51.4% | 39 | 47 | +20.2% | 5 |
| FY16E $3.3 (last full year, FY15) (2017-01-06 to 2017-02-17) | 7 | +30.4% | +24.2% to +37.6% | 3 | 7 | +18.6% | 0 |
| FY17E $1.75 (last full year, FY16) (2017-02-24 to 2017-12-29) | 45 | +39.0% | +18.6% to +51.4% | 36 | 40 | +20.7% | 5 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | +30.4% | +24.2% to +37.6% | 3 | 7 | +18.6% | 0 |
| latest print Q4 2016 (2017-02-24 to 2017-04-21) | 9 | +40.3% | +33.3% to +42.0% | 9 | 9 | +18.3% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +45.2% | +38.0% to +51.4% | 13 | 13 | +24.0% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | +37.7% | +31.2% to +41.9% | 13 | 14 | +22.1% | 0 |
| latest print Q3 2017 (2017-11-01 to 2017-12-29) | 9 | +22.1% | +18.6% to +34.6% | 1 | 4 | +13.5% | 5 |
3y (52 dates with one): 1 of 52 cleared, 5 beat SPY; range +2.4% to +52.9%
1y range 3.2 30.7 excess 2y -4.2 24.8
drawdown -12.6 -11.5
landing {'BASE': 28, 'BULL': 135, 'XBULL': 45}

# PEG 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PEG 2018-2021"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PEG.json`, `retro/build_peg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/peg/findings_tables.py 2018,2019,2020,2021` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock traded at $47-55 in 2018, $57-63 in 2019 and the start of 2020, fell to $37.82 on 2020-03-20 in the COVID-19 crash, recovered to
$52-61 by late 2020 and ended 2021 at $66.73. Two-year total returns were positive on most dates (median +11.0% for 2018's dates, +10.1%
for 2019's, +24.7% for 2020's, +7.0% for 2021's), but only the 2020 crash-and-rebound dates cleared the 15%/yr hurdle (20 of 53, all from
2020-03-13 to 2020-09-18). SPY beat the stock on every 2019 date and on 42 of 52 2018 dates; the stock beat SPY on 43 of 52 2021 dates
(SPY's 2022 fall). Calls held on 128 of 209 dates (42 of 52 in 2018, 52 of 52 in 2019, 26 of 53 in 2020, 8 of 52 in 2021).

## Observations (hypotheses)

1. **RICH on 208 of 209 dates was right about the hurdle but not about the direction.** No RICH date of 2018, 2019 or 2021 cleared
   15%/yr, yet the median two-year return was positive in every year (+7% to +11%): a regulated-heavy utility priced at 15-22x against
   its own 2008-2017 median of 12.6-14.5x kept that premium (the multiple rerated upward as PSE&G's share of earnings grew and the merchant
   fleet shrank). The own-history P/E window reads a business-mix shift as overvaluation. Hypothesis: when a company's earnings mix moves
   toward regulated returns, a ten-year own-multiple window lags the market's rerating; test a mix-aware window on other utilities.
2. **The seven January-February 2018 dates on FY16's $1.75** (27-29x the depressed Hudson/Mercer year) were the most "overvalued" by the
   method and returned +24% to +30% (2 held): the rollover rule anchored on a year the company's own operating figure ($2.90) shows was
   distorted, though not enough to fail the one-off test. Hypothesis: a year's GAAP EPS that is under 65% of the company's operating
   figure is a weak anchor even when it passes the AAPL test.
3. **The one CHEAP date (2020-03-20, 11.4x, 3% above the EPP floor) returned +87.3% over two years** and cleared the hurdle; the RICH
   dates around it (2020-03-13 to 2020-05-15) returned +40% to +69%. The class was RICH at 13-14x in a crash that took the stock below its
   own median only for a week. The sensitivities that moved classes (operating EPS throughout, FY2019 without its charges, a five-year
   window) all moved exactly those March-April 2020 dates (to FAIR or CHEAP), which is where the hindsight labels say a call mattered.
4. **BEAR at -47.0%/yr (FY2016's plant-retirement year) on every date** left the bear scenario at $5-10 a share, never approached (the
   trough was $37.82); scenario landings at two years: BULL 179, BASE 21, XBULL 9, BEAR 0. As in 2008-2017, a single one-off-heavy GAAP year
   kept below the one-off test sets an unreachable bear.
5. **The operating guides were met or beaten every year** (2018 $3.12 against $3.00-3.20, 2019 $3.28, 2020 $3.43, 2021 raised twice), and
   using them as fields would have moved only one class: the NDT/MTM-basis rule cost little here, unlike the 2009 and 2010-2013 batches'
   larger effects.
6. Profile drift: today's profile reads PSEG as DURABLE, risk 1 (a regulated New Jersey utility plus nuclear); on these dates the filings
   gave DURABLE, risk 2 and no theme in scope. Nothing of it enters a model.

## Tables
## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +11.0% | -15.3% to +29.9% | 0 | 10 | +7.9% | 42 |
| FY17E $1.75 (last full year, FY16) (2018-01-05 to 2018-02-16) | 7 | +25.8% | +23.7% to +29.9% | 0 | 5 | +19.1% | 2 |
| FY18E $3.1 (last full year, FY17) (2018-02-23 to 2018-12-28) | 45 | +9.3% | -15.3% to +25.9% | 0 | 5 | +5.6% | 40 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +25.8% | +23.7% to +29.9% | 0 | 5 | +19.1% | 2 |
| latest print Q4 2017 (2018-02-23 to 2018-04-27) | 10 | +11.0% | -15.3% to +25.9% | 0 | 5 | +18.2% | 5 |
| latest print Q1 2018 (2018-05-01 to 2018-07-27) | 13 | +2.4% | -2.2% to +16.4% | 0 | 0 | +8.2% | 13 |
| latest print Q2 2018 (2018-08-02 to 2018-10-26) | 13 | +10.2% | +5.4% to +19.1% | 0 | 0 | +3.1% | 13 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +15.9% | +8.2% to +19.3% | 0 | 0 | +0.3% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +20.5% to +40.1%
1y range 6.3 29.0 excess 2y -42.5 13.6
drawdown -41.8 -11.5

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +10.1% | -1.9% to +21.7% | 0 | 0 | -3.3% | 52 |
| FY18E $3.1 (last full year, FY17) (2019-01-04 to 2019-02-22) | 8 | +16.0% | +6.3% to +21.7% | 0 | 0 | +1.9% | 8 |
| FY19E $2.83 (last full year, FY18) (2019-02-28 to 2019-12-27) | 44 | +9.1% | -1.9% to +18.3% | 0 | 0 | -3.4% | 44 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +16.0% | +6.3% to +21.7% | 0 | 0 | +1.9% | 8 |
| latest print Q4 2018 (2019-02-28 to 2019-04-26) | 9 | +7.9% | -1.9% to +14.2% | 0 | 0 | -8.2% | 9 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +9.1% | +4.8% to +14.0% | 0 | 0 | -5.1% | 13 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +9.0% | +1.4% to +18.3% | 0 | 0 | -2.1% | 13 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +15.0% | +7.7% to +18.2% | 0 | 0 | +2.3% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -1.8% to +39.9%
1y range -33.4 20.7 excess 2y -49.1 -23.5
drawdown -41.8 -40.3

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +24.7% | -4.1% to +69.3% | 19 | 19 | +18.0% | 25 |
| class CHEAP, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +87.3% | +87.3% to +87.3% | 1 | 0 | +66.9% | 1 |
| FY19E $2.83 (last full year, FY18) (2020-01-03 to 2020-02-21) | 8 | +18.3% | +10.8% to +22.7% | 0 | 0 | +4.7% | 8 |
| FY20E $3.33 (last full year, FY19) (2020-02-27 to 2020-12-31) | 45 | +30.3% | -4.1% to +87.3% | 20 | 19 | +21.0% | 18 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +18.3% | +10.8% to +22.7% | 0 | 0 | +4.7% | 8 |
| latest print Q4 2019 (2020-02-27 to 2020-05-01) | 10 | +51.7% | +30.3% to +87.3% | 8 | 0 | +29.9% | 3 |
| latest print Q1 2020 (2020-05-05 to 2020-07-24) | 12 | +40.0% | +17.4% to +59.8% | 8 | 9 | +29.7% | 2 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +24.7% | -4.1% to +38.0% | 4 | 6 | +18.0% | 7 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +11.7% | +5.2% to +14.2% | 0 | 4 | +11.7% | 6 |
3y (53 dates with one): 2 of 53 cleared, 1 beat SPY; range +7.6% to +73.3%
1y range -2.2 61.0 excess 2y -32.2 17.2
drawdown -40.3 -12.8

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +7.0% | -1.7% to +21.4% | 0 | 43 | -0.9% | 8 |
| FY20E $3.33 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +12.6% | +9.7% to +16.6% | 0 | 7 | +9.6% | 0 |
| FY21E $3.76 (last full year, FY20) (2021-02-26 to 2021-12-31) | 45 | +6.6% | -1.7% to +21.4% | 0 | 36 | -1.2% | 8 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +12.6% | +9.7% to +16.6% | 0 | 7 | +9.6% | 0 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +8.6% | +5.1% to +21.4% | 0 | 10 | +6.0% | 0 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +8.9% | +2.8% to +13.4% | 0 | 12 | -0.5% | 1 |
| latest print Q2 2021 (2021-08-04 to 2021-10-29) | 13 | +2.0% | -0.3% to +6.9% | 0 | 8 | -2.9% | 4 |
| latest print Q3 2021 (2021-11-03 to 2021-12-31) | 9 | +6.1% | -1.7% to +9.2% | 0 | 6 | -3.7% | 3 |
3y (52 dates with one): 7 of 52 cleared, 28 beat SPY; range +9.0% to +63.2%
1y range -11.6 24.3 excess 2y -4.5 14.0
drawdown -28.4 -28.4

# PEG 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 258 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PEG 2022-2026"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PEG.json`, `retro/build_peg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/peg/findings_tables.py 2022,2023,2024` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`). The 104 dates from 2024-12-20 have no two-year horizon yet (the 52 to 2025-12-12 have a one-year one).

## What happened, in one paragraph

The stock traded at $54-74 in 2022 (high in April, low in October), $56-65 in 2023, rose from $58 in January 2024 to $94 in November 2024,
held $78-89 in 2025 and fell from $86 in February 2026 to $67 in September 2026, ending the range at $71.92. Two-year total returns were
positive on almost every date with one (median +26.9% for the FY2022E dates of 2022, +41.2% for 2023's FY2023E dates, +10.4% for 2024's
FY2024E dates); the hurdle was cleared on 18 of 52 2022 dates, 50 of 52 2023 dates and 12 of 50 2024 dates, and SPY was beaten on 10, 9
and 11. One-year returns from the 2025 dates were flat to negative (RICH 46: median -0.6%, none beat SPY; FAIR 6: median -5.4%). Scenario
landings at two years: BULL 77, BASE 59, XBULL 18, BEAR 0.

## Observations (hypotheses)

1. **The classes ranked the outcomes in order:** CHEAP 7 dates, median two-year return +58.8% (5 cleared the hurdle); FAIR 37, +41.9%;
   RICH 110, +28.3%. The CHEAP dates were the two after the Q4 2021 print and five in November-December 2022, each with BASE carrying a
   high revenue growth rate (+27.2%, +19.4%) from MTM-swollen operating revenues; they worked, but for a reason the method did not see.
2. **The MTM-depressed FY2022 ($2.06 GAAP against the company's operating $3.47) as the FY2023E anchor** made every 2023 date FAIR or RICH
   at 27-32x; the 32 RICH dates of 2023 returned +30% to +55% over two years and 31 cleared the hurdle (call held on 0 of 32). This repeats
   the 2018 observation on FY2016: a GAAP year far under the company's operating figure, kept because the shortfall is a recurring mark
   rather than a listed one-off, is a weak anchor. Hypothesis (as in 2018-2021, now on marks): a year whose GAAP EPS is under 65% of the
   company's operating figure should not anchor alone; test on other mark-heavy utilities (NEE, D, AEP, DTE).
3. **The MTM-swollen FY2023 ($5.13 against operating $3.48) as the FY2024E anchor** put the stock at 12-18x, yet the class stayed RICH on
   all 52 dates because BASE took Q4 2023's -17.0% and Q1 2024's -26.5% revenue growth (the same marks leaving operating revenues). The
   2024 RICH dates returned -20.5% to +52.7% (median -3.1% for the AVOID tier; the dates after the Q2 and Q3 2024 prints negative, so the
   call held on 35 of 42 FY2024E dates). Revenue growth of a company with large MTM marks in revenue is a noisy BASE input.
4. **The EPS-basis alternatives did not rank better in hindsight.** With every operating guide a field, CHEAP 13 / FAIR 37 / RICH 104
   returned medians of +37.5% / +46.0% / +24.1%; with FY2022-FY2025 at operating EPS, CHEAP 20 / FAIR 36 / RICH 98 returned +40.5% /
   +44.9% / +25.1%; with FY2021 kept at $3.65, +39.1% / +44.9% / +28.4%. The main reading kept the order CHEAP > FAIR > RICH; each
   alternative breaks it at CHEAP. (Hindsight only; no rule changes.)
5. **The operating guides were met every year** (2022 $3.47 against $3.40-3.50, 2023 $3.48 against $3.40-3.50, 2024 $3.68 against
   $3.64-3.68, 2025 $4.05 against $4.00-4.06), as in 2018-2021; the NDT/MTM-basis rule left them unused (87 classes).
6. **BEAR at -47.0%/yr (FY2016) to February 2026 and -31.0%/yr (FY2024 against the MTM-swollen FY2023) after** was never approached
   (the trough was $53.81 in October 2022); as in every PEG range, a single depressed GAAP year sets an unreachable bear.
7. Profile drift: today's profile reads PSEG as DURABLE, risk 1 (a regulated New Jersey utility plus nuclear); on these dates the filings
   gave DURABLE, risk 2 and no theme in scope (AI words read as a cyber risk and data-center load). Nothing of it enters a model.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-09-23) | 28 | +23.1% | -6.0% to +47.0% | 4 | 0 | -3.2% | 24 |
| class CHEAP, legacy tier WATCHLIST (2022-02-25 to 2022-12-16) | 6 | +58.8% | +0.5% to +64.9% | 4 | 3 | +23.4% | 4 |
| class FAIR, legacy tier WATCHLIST (2022-03-04 to 2022-12-30) | 17 | +45.5% | -3.6% to +74.6% | 9 | 6 | +20.5% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2022-11-01 to 2022-11-01) | 1 | +63.2% | +63.2% to +63.2% | 1 | 1 | +26.7% | 1 |
| FY21E $3.76 (last full year, FY20) (2022-01-07 to 2022-02-18) | 7 | -3.7% | -6.0% to -0.7% | 0 | 0 | -7.1% | 7 |
| FY22E $3.76 (last full year, FY20) (2022-02-25 to 2022-12-30) | 45 | +26.9% | -3.6% to +74.6% | 18 | 10 | -0.6% | 31 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | -3.7% | -6.0% to -0.7% | 0 | 0 | -7.1% | 7 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | +0.5% | -3.6% to +5.7% | 0 | 0 | -9.9% | 0 |
| latest print Q1 2022 (2022-05-04 to 2022-07-29) | 13 | +20.9% | +8.2% to +33.7% | 1 | 0 | -1.4% | 12 |
| latest print Q2 2022 (2022-08-03 to 2022-10-28) | 13 | +34.7% | +23.1% to +74.6% | 8 | 5 | +4.0% | 10 |
| latest print Q3 2022 (2022-11-01 to 2022-12-30) | 9 | +58.8% | +45.5% to +64.9% | 9 | 5 | +23.4% | 9 |
3y (52 dates with one): 9 of 52 cleared, 5 beat SPY; range +17.4% to +66.4%
1y range -10.9 17.2 excess 2y -25.6 15.0
drawdown -28.4 -16.0

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2023-01-06 to 2023-02-17) | 7 | +44.3% | +41.7% to +53.6% | 7 | 0 | +26.7% | 7 |
| class RICH, legacy tier AVOID (2023-02-22 to 2023-12-29) | 32 | +43.0% | +30.3% to +54.5% | 31 | 6 | +36.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-05-03 to 2023-07-28) | 13 | +37.5% | +31.2% to +45.2% | 12 | 3 | +32.7% | 13 |
| FY22E $3.76 (last full year, FY20) (2023-01-06 to 2023-02-17) | 7 | +44.3% | +41.7% to +53.6% | 7 | 0 | +26.7% | 7 |
| FY23E $2.06 (last full year, FY22) (2023-02-22 to 2023-12-29) | 45 | +41.2% | +30.3% to +54.5% | 43 | 9 | +33.8% | 13 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +44.3% | +41.7% to +53.6% | 7 | 0 | +26.7% | 7 |
| latest print Q4 2022 (2023-02-22 to 2023-04-28) | 10 | +43.2% | +30.3% to +49.8% | 9 | 4 | +29.8% | 0 |
| latest print Q1 2023 (2023-05-03 to 2023-07-28) | 13 | +37.5% | +31.2% to +45.2% | 12 | 3 | +32.7% | 13 |
| latest print Q2 2023 (2023-08-02 to 2023-10-27) | 13 | +46.2% | +38.9% to +54.5% | 13 | 2 | +38.8% | 0 |
| latest print Q3 2023 (2023-11-01 to 2023-12-29) | 9 | +37.0% | +32.7% to +43.0% | 9 | 0 | +33.8% | 0 |
3y (50 dates with one): 3 of 52 cleared, 0 beat SPY; range +26.6% to +60.7%
1y range -1.1 64.7 excess 2y -27.8 7.3
drawdown -18.4 -16.0

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-13) | 31 | -3.1% | -20.5% to +52.7% | 8 | 5 | -0.2% | 23 |
| class RICH, legacy tier ACCUMULATE (2024-02-27 to 2024-03-22) | 4 | +39.1% | +29.8% to +47.8% | 3 | 4 | +28.7% | 0 |
| class RICH, legacy tier WATCHLIST (2024-03-28 to 2024-07-19) | 15 | +17.0% | +9.2% to +33.8% | 1 | 2 | +12.4% | 12 |
| FY23E $2.06 (last full year, FY22) (2024-01-05 to 2024-02-23) | 8 | +46.4% | +36.5% to +52.7% | 8 | 5 | +40.1% | 0 |
| FY24E $5.13 (last full year, FY23) (2024-02-27 to 2024-12-13) | 42 | +10.4% | -20.5% to +47.8% | 4 | 6 | +7.4% | 35 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +46.4% | +36.5% to +52.7% | 8 | 5 | +40.1% | 0 |
| latest print Q4 2023 (2024-02-27 to 2024-04-26) | 9 | +31.7% | +26.4% to +47.8% | 4 | 6 | +24.8% | 2 |
| latest print Q1 2024 (2024-05-01 to 2024-07-26) | 13 | +12.6% | +9.2% to +22.0% | 0 | 0 | +10.5% | 13 |
| latest print Q2 2024 (2024-07-31 to 2024-11-01) | 14 | -7.9% | -20.5% to +3.6% | 0 | 0 | -4.6% | 14 |
| latest print Q3 2024 (2024-11-05 to 2024-12-13) | 6 | -9.6% | -14.7% to -6.6% | 0 | 0 | -12.1% | 6 |
3y: none yet
1y range -9.4 56.8 excess 2y -57.4 13.3
drawdown -29.6 -18.4
