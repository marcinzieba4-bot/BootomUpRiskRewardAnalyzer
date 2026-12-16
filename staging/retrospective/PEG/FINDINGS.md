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
