# AIR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/AIR.json`, `retro/build_air.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
(Rebuilt on 2026-12-24 without the company's site; no class or return changed.) Tables: `python3 retro/generators/air/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`: the hurdle cleared or SPY beaten). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar
rate. `SERIES.md` prints "$" before euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far fewer
independent observations, here about one fall and one recovery.

## What happened, in one paragraph

EADS fell from €20.75 (2008-01-04) to a lowest weekly close of €8.86 (2009-03-27) and ended 2009 at €14.09. The models said CHEAP on every date.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 105 | +49.6% | -31.0% to +130.1% | 74 | 91 | 98 |

## Observations (hypotheses)

1. **The call held on 98 of 105 dates, but it cannot be credited to the class.** One class on every date separates nothing: the same result would come from
   "always buy". The returns follow the entry price: a median of -15.0% on the ten dates to 2008-03-07, +106.9% on the nine from 2009-03-11.
2. **CHEAP was early.** 25 of the 26 dates of the first half of 2008 lost money over the next six months (median -18.3%), and the worst drawdown from 2008-01-04 was -59.2%. A low
   multiple of a three-year-old profit gives no timing.
3. **The result leans on 2006 being left out.** Kept at its €0.12, 62 dates to 2009-03-06 would have read RICH; their median two-year return was
   +31.4%, and 55 of the 62 calls held as CHEAP. That speaks for the rule in this one episode only; choosing a rule by it would be tuning.
4. **The five signals never mattered.** At BEAR or at XBULL no class moves: the P/E (at or under its tenth percentile on 81 dates) decides alone. In Q1 and Q3 2009 revenue, EBIT
   margin and cash margin were all down on the year while two-year returns were at their best. Hypothesis for cyclical shares: operating signals lag the price at a trough. Test it elsewhere.
5. **Scenarios sat too high:** 74 dates landed nearest BEAR and 31 nearest BASE, none nearest BULL or XBULL, although the returns were large. XBULL's growth rate
   is that of 2003-2005, the recovery from the last trough.
6. **The A400M and A380 charges did not stop.** Each year's outlook left them out or called them uncertain, and each year brought another. Hypothesis: a company whose
   "one-time" charges return every year should have them flagged as recurring.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +23.8% | -31.0% to +83.0% | 21 | 45 | -1.1% | 45 |
| FY07E €2.11 (2008-01-04 to 2008-03-07) | 10 | -15.0% | -31.0% to -7.0% | 0 | 4 | -27.2% | 4 |
| FY08E €2.11 (2008-03-12 to 2008-12-24) | 42 | +33.0% | -15.7% to +83.0% | 21 | 41 | +7.3% | 41 |
| latest print Q3 2007 (2008-01-04 to 2008-03-07) | 10 | -15.0% | -31.0% to -7.0% | 0 | 4 | -27.2% | 4 |
| latest print Q4 2007 (2008-03-12 to 2008-05-09) | 9 | -3.2% | -15.7% to +10.5% | 0 | 8 | -13.1% | 8 |
| latest print Q1 2008 (2008-05-15 to 2008-07-25) | 11 | +29.8% | -1.2% to +60.2% | 5 | 11 | +7.3% | 11 |
| latest print Q2 2008 (2008-07-31 to 2008-11-07) | 15 | +42.8% | +14.7% to +83.0% | 9 | 15 | +17.4% | 15 |
| latest print Q3 2008 (2008-11-14 to 2008-12-24) | 7 | +55.1% | +41.7% to +64.3% | 7 | 7 | +40.8% | 7 |

3y (52 dates with one): 25 of 52 cleared, 51 beat SPY; range -12.0% to +124.0%

1y range -41.5 54.2 excess 2y -14.7 69.4

drawdown -59.2 -41.1

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +75.0% | +35.5% to +130.1% | 53 | 46 | +56.5% | 53 |
| FY08E €2.11 (2009-01-02 to 2009-03-06) | 10 | +63.4% | +41.3% to +96.6% | 10 | 3 | +32.1% | 10 |
| FY09E €1.95 (2009-03-11 to 2009-12-31) | 43 | +78.9% | +35.5% to +130.1% | 43 | 43 | +62.9% | 43 |
| latest print Q3 2008 (2009-01-02 to 2009-03-06) | 10 | +63.4% | +41.3% to +96.6% | 10 | 3 | +32.1% | 10 |
| latest print Q4 2008 (2009-03-11 to 2009-05-08) | 9 | +106.9% | +75.0% to +130.1% | 9 | 9 | +78.5% | 9 |
| latest print Q1 2009 (2009-05-13 to 2009-07-24) | 11 | +97.4% | +85.9% to +117.8% | 11 | 11 | +66.3% | 11 |
| latest print Q2 2009 (2009-07-29 to 2009-11-13) | 16 | +50.1% | +35.5% to +84.4% | 16 | 16 | +46.4% | 16 |
| latest print Q3 2009 (2009-11-17 to 2009-12-31) | 7 | +75.0% | +58.2% to +83.0% | 7 | 7 | +63.9% | 7 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +61.0% to +252.4%

1y range 2.0 75.2 excess 2y -9.5 66.1

drawdown -41.1 -20.9

landing (2008-2009) {'BEAR': 74, 'BASE': 31}

# AIR 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR 2010-2013"). The same limits apply as above: hypotheses for the live model, never inputs, and 209 overlapping weeks are far fewer independent
observations, here one long rise. Tables: `python3 retro/generators/air/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

EADS rose from €14.35 (2010-01-08) to €55.81 (2013-12-31). The models said CHEAP to 2011-03-04 and RICH on most dates after it, so they left the share after the first third of the rise.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 69 | +73.2% | +33.4% to +115.6% | 69 | 69 | 69 |
| FAIR | 14 | +62.3% | +44.7% to +92.3% | 14 | 13 | 3 |
| RICH | 126 | +74.7% | +14.0% to +156.8% | 109 | 113 | 6 |
| all | 209 | | +14.0% to +156.8% | 192 | 195 | 78 |

## Observations (hypotheses)

1. **The class did not separate good entries from bad.** RICH dates returned as much as CHEAP ones (medians +74.7% and +73.2%), and no date lost money over two years. "Always buy" beat the model.
2. **RICH failed because the EPS was a trough.** From 2011-03-10 the P/E ran on €0.68 to €1.39, while the company's own EPS before one-offs went 0.86, 1.39, 2.24. All 90 RICH calls before
   2013-02-28 missed the hurdle test (median return +93.0%). Hypothesis for cyclical shares: a high P/E on recovering earnings is not a warning. Test it elsewhere.
3. **CHEAP rested on an old EPS and was right all the same.** On the 52 dates from 2010-03-10 the P/E used 2008's €1.95. Scaled with the 2010 outlook those dates would have read RICH, and
   returned a median of +69.2%. Leaving 2009 out helped here; choosing the rule for that would be tuning.
4. **The outlook's floors said more than the rule could use.** "Significant improvement" in 2012 (said from March 2011) and "above €1.65", then "above €1.85", gave no field. Read as points the floors
   would have turned only 10 of the 126 RICH dates.
5. **RICH worked best at the end.** The six RICH calls that held all date from 2013-09-27 on, at 19x to 22x the outlook's €2.50, when growth in EPS was already in the figure.
6. **Scenarios sat too low this time:** 96 dates landed nearest BULL, 71 nearest XBULL, 42 nearest BASE and none nearest BEAR, the reverse of 2008-2009.
7. **The governance reform and the buyback of 2012-2013 left no trace in the classes**, because the rules hold them as text; the share rose from €29.80 (2012-12-07) to €55.81 in the following year.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-30) | 52 | +72.2% | +33.4% to +115.6% | 52 | 52 | +50.7% | 52 |
| FY09E €1.95 (2010-01-08 to 2010-03-05) | 9 | +81.9% | +73.6% to +96.9% | 9 | 9 | +50.7% | 9 |
| FY10E €1.95 (2010-03-10 to 2010-12-30) | 43 | +69.2% | +33.4% to +115.6% | 43 | 43 | +49.6% | 43 |
| latest print Q3 2009 (2010-01-08 to 2010-03-05) | 9 | +81.9% | +73.6% to +96.9% | 9 | 9 | +50.7% | 9 |
| latest print Q4 2009 (2010-03-10 to 2010-05-07) | 9 | +106.0% | +98.2% to +115.6% | 9 | 9 | +57.3% | 9 |
| latest print Q1 2010 (2010-05-14 to 2010-07-23) | 11 | +71.6% | +53.1% to +84.6% | 11 | 11 | +48.6% | 11 |
| latest print Q2 2010 (2010-07-30 to 2010-11-05) | 15 | +54.7% | +33.4% to +74.3% | 15 | 15 | +43.9% | 15 |
| latest print Q3 2010 (2010-11-12 to 2010-12-30) | 8 | +68.7% | +44.5% to +70.8% | 8 | 8 | +56.6% | 8 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +120.2% to +220.9%

1y range 8.6 58.3 excess 2y 1.9 92.4

drawdown -21.8 -20.9

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-03-04) | 9 | +68.1% | +58.2% to +106.0% | 9 | 9 | +38.5% | 9 |
| class RICH, legacy tier AVOID (2011-03-10 to 2011-12-30) | 43 | +111.4% | +75.6% to +156.8% | 43 | 43 | +60.1% | 0 |
| FY10E €1.95 (2011-01-07 to 2011-03-04) | 9 | +68.1% | +58.2% to +106.0% | 9 | 9 | +38.5% | 9 |
| FY11E €0.68 (2011-03-10 to 2011-11-04) | 35 | +105.6% | +75.6% to +148.8% | 35 | 35 | +49.1% | 0 |
| FY11E €0.9 (2011-11-11 to 2011-12-30) | 8 | +146.9% | +130.0% to +156.8% | 8 | 8 | +87.9% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-03-04) | 9 | +68.1% | +58.2% to +106.0% | 9 | 9 | +38.5% | 9 |
| latest print Q4 2010 (2011-03-10 to 2011-05-06) | 9 | +94.0% | +81.3% to +122.0% | 9 | 9 | +47.3% | 0 |
| latest print Q1 2011 (2011-05-13 to 2011-07-22) | 11 | +84.7% | +75.6% to +108.7% | 11 | 11 | +44.8% | 0 |
| latest print Q2 2011 (2011-07-29 to 2011-11-04) | 15 | +118.7% | +87.6% to +148.8% | 15 | 15 | +69.8% | 0 |
| latest print Q3 2011 (2011-11-11 to 2011-12-30) | 8 | +146.9% | +130.0% to +156.8% | 8 | 8 | +87.9% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +77.0% to +198.6%

1y range 14.6 62.8 excess 2y 40.1 102.9

drawdown -21.8 -21.8

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 39 | +74.7% | +41.1% to +128.1% | 39 | 35 | +68.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-09-14 to 2012-11-30) | 8 | +97.4% | +77.6% to +105.5% | 8 | 8 | +98.6% | 8 |
| class FAIR, legacy tier ACCUMULATE (2012-10-05 to 2012-10-05) | 1 | +92.3% | +92.3% to +92.3% | 1 | 1 | +90.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-10-19 to 2012-12-14) | 4 | +72.0% | +45.4% to +78.3% | 4 | 3 | +85.3% | 1 |
| FY11E €0.9 (2012-01-06 to 2012-03-02) | 9 | +100.0% | +92.6% to +128.1% | 9 | 9 | +71.4% | 0 |
| FY12E €1.39 (2012-03-09 to 2012-07-20) | 20 | +75.7% | +59.6% to +108.1% | 20 | 20 | +70.3% | 0 |
| FY12E €1.95 (2012-07-27 to 2012-12-28) | 23 | +71.8% | +41.1% to +105.5% | 23 | 18 | +82.8% | 9 |
| latest print Q3 2011 (2012-01-06 to 2012-03-02) | 9 | +100.0% | +92.6% to +128.1% | 9 | 9 | +71.4% | 0 |
| latest print Q4 2011 (2012-03-09 to 2012-05-11) | 10 | +73.8% | +64.0% to +79.4% | 10 | 10 | +57.6% | 0 |
| latest print Q1 2012 (2012-05-17 to 2012-07-20) | 10 | +93.0% | +59.6% to +108.1% | 10 | 10 | +83.8% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-11-02) | 15 | +69.1% | +41.1% to +105.5% | 15 | 13 | +82.8% | 4 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +88.4% | +43.5% to +99.3% | 8 | 5 | +90.3% | 5 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +78.1% to +177.5%

1y range 26.1 110.2 excess 2y -8.1 82.3

drawdown -29.0 -21.8

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 44 | +39.2% | +14.0% to +56.2% | 27 | 35 | +17.5% | 6 |
| class FAIR, legacy tier WATCHLIST (2013-02-28 to 2013-05-10) | 8 | +56.0% | +44.7% to +66.2% | 8 | 8 | +22.8% | 2 |
| class FAIR, legacy tier ACCUMULATE (2013-04-12 to 2013-04-12) | 1 | +68.0% | +68.0% to +68.0% | 1 | 1 | +30.1% | 0 |
| FY12E €1.95 (2013-01-04 to 2013-02-22) | 8 | +42.1% | +38.0% to +49.9% | 8 | 5 | +39.1% | 0 |
| FY13E €2.5 (2013-02-28 to 2013-12-31) | 45 | +42.4% | +14.0% to +68.0% | 28 | 39 | +17.5% | 8 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +42.1% | +38.0% to +49.9% | 8 | 5 | +39.1% | 0 |
| latest print Q4 2012 (2013-02-28 to 2013-05-10) | 11 | +55.6% | +44.7% to +68.0% | 11 | 11 | +22.7% | 2 |
| latest print Q1 2013 (2013-05-15 to 2013-07-26) | 11 | +48.4% | +41.2% to +56.2% | 11 | 11 | +18.9% | 0 |
| latest print Q2 2013 (2013-08-01 to 2013-11-08) | 15 | +27.3% | +15.1% to +49.0% | 5 | 11 | +16.1% | 4 |
| latest print Q3 2013 (2013-11-15 to 2013-12-31) | 8 | +26.0% | +14.0% to +33.8% | 1 | 6 | +8.7% | 2 |

3y (53 dates with one): 14 of 53 cleared, 22 beat SPY; range +4.9% to +105.9%

1y range -25.3 85.1 excess 2y -6.1 31.1

drawdown -29.0 -29.0

landing (2010-2013) {'BASE': 42, 'BULL': 96, 'XBULL': 71}

# AIR 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models of 2014-2017 were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR 2014-2017"). The same limits apply as above: hypotheses for the live model, never inputs, and 208 overlapping weeks are far fewer independent
observations, here a sideways year and a half and one long rise. Tables: `python3 retro/generators/air/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share went from €55.28 (2014-01-10) down to €40.71 (2014-12-12), traded between €42 and €68 in 2015 and 2016 and ended 2017 at €83.00. The models said RICH on 182 dates and FAIR on 26, never CHEAP.
No date lost money over two years.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| RICH | 182 | +40.3% | +0.1% to +93.6% | 106 | 162 | 20 |
| FAIR | 26 | +103.8% | +32.2% to +121.8% | 26 | 25 | 5 |
| all | 208 | +48.3% | +0.1% to +121.8% | 132 | 187 | 25 |

## Observations (hypotheses)

1. **RICH was wrong as a call and right as a ranking.** It held on 20 of 182 dates, but the 26 FAIR dates did better (median +103.8% against +40.3%). Unlike in 2010-2013 the class put the better entries first;
   it set the level too low.
2. **RICH held only where the EPS had just been reset.** All 20 RICH calls that held fall between 2014-01-17 and 2015-08-28, on €2.50, €1.85 and €2.99. On the 97 dates at €3.43, from 2016-02-25 on, not one call held and every date
   cleared the hurdle (median +69.3%).
3. **2016's charges did not matter to the class, and hardly to the share.** Left out or kept at €1.29, no class moves. The 45 dates of 2017 after the €2.2 billion A400M year read RICH and returned a median of +66.4%.
   Hypothesis: a charge the company sizes and names is a poor reason to sell a share with a full order book. Test it elsewhere.
4. **The seam at 2013 cost something.** The change from EPS before one-offs to reported EPS makes a "worst year" of -17% that never happened, and with it a deeper BEAR. Without it 15 to 46 dates of 2015 and 2016 read cheaper, and 2016 held
   the best entries. That argues for reading a history on one basis; choosing it here for that reason would be tuning.
5. **An outlook in words was no help to the rule.** "Stable" EPS for 2016 and "mid-single-digit" growth for 2017 gave no field, and none would have moved a class.
6. **Scenarios:** 207 of 208 dates landed nearest BULL, one nearest BASE. Across the three ranges built so far the landing went from BEAR (2008-2009) to BULL and XBULL (2010-2013) to BULL.
7. **The 2-year window flatters 2017.** Over three years, which run into 2020, only 9 of the 52 dates of 2017 cleared the hurdle and the range is -27.0% to +119.2%.

## Tables

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-24) | 51 | +16.8% | +0.1% to +57.7% | 3 | 38 | +16.8% | 13 |
| FY13E €2.5 (2014-01-10 to 2014-02-21) | 7 | +9.2% | +0.1% to +13.6% | 0 | 4 | +13.1% | 3 |
| FY14E €1.85 (2014-02-27 to 2014-12-24) | 44 | +17.5% | +3.4% to +57.7% | 3 | 34 | +18.3% | 10 |
| latest print Q3 2013 (2014-01-10 to 2014-02-21) | 7 | +9.2% | +0.1% to +13.6% | 0 | 4 | +13.1% | 3 |
| latest print Q4 2013 (2014-02-27 to 2014-05-09) | 11 | +17.3% | +9.8% to +24.8% | 0 | 9 | +17.4% | 2 |
| latest print Q1 2014 (2014-05-14 to 2014-07-25) | 11 | +11.9% | +3.4% to +23.0% | 0 | 5 | +17.0% | 6 |
| latest print Q2 2014 (2014-07-31 to 2014-11-07) | 15 | +17.5% | +11.5% to +27.1% | 0 | 13 | +21.2% | 2 |
| latest print Q3 2014 (2014-11-14 to 2014-12-24) | 7 | +27.7% | +21.5% to +57.7% | 3 | 7 | +15.4% | 0 |

3y (51 dates with one): 33 of 51 cleared, 43 beat SPY; range +20.3% to +123.7%

1y range -18.1 60.4 excess 2y -9.0 44.6

drawdown -29.2 -24.9

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 47 | +28.1% | +12.9% to +57.3% | 19 | 40 | +4.5% | 7 |
| class FAIR, legacy tier WATCHLIST (2015-09-04 to 2015-10-16) | 6 | +43.6% | +32.2% to +52.2% | 6 | 5 | +23.8% | 5 |
| FY14E €1.85 (2015-01-02 to 2015-02-20) | 8 | +39.4% | +31.6% to +57.3% | 7 | 8 | +18.6% | 0 |
| FY15E €2.99 (2015-02-27 to 2015-12-30) | 45 | +28.0% | +12.9% to +52.2% | 18 | 37 | +4.2% | 12 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +39.4% | +31.6% to +57.3% | 7 | 8 | +18.6% | 0 |
| latest print Q4 2014 (2015-02-27 to 2015-04-24) | 9 | +19.1% | +14.0% to +28.0% | 0 | 8 | -6.1% | 1 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +27.3% | +17.8% to +34.1% | 1 | 11 | +0.8% | 2 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +33.3% | +12.9% to +52.2% | 8 | 8 | +18.5% | 9 |
| latest print Q3 2015 (2015-10-30 to 2015-12-30) | 10 | +37.9% | +30.0% to +42.2% | 9 | 10 | +13.6% | 0 |

3y (53 dates with one): 46 of 53 cleared, 53 beat SPY; range +38.0% to +108.5%

1y range -21.4 53.6 excess 2y -10.6 44.2

drawdown -29.2 -22.5

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 30 | +67.9% | +36.6% to +93.6% | 30 | 30 | +50.1% | 0 |
| class RICH, legacy tier WATCHLIST (2016-05-06 to 2016-05-20) | 2 | +87.9% | +85.1% to +87.9% | 2 | 2 | +53.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-06-03 to 2016-11-04) | 20 | +106.7% | +89.6% to +121.8% | 20 | 20 | +75.7% | 0 |
| FY15E €2.99 (2016-01-08 to 2016-02-19) | 7 | +65.1% | +51.9% to +76.5% | 7 | 7 | +34.1% | 0 |
| FY16E €3.43 (2016-02-25 to 2016-12-30) | 45 | +85.8% | +36.6% to +121.8% | 45 | 45 | +65.2% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +65.1% | +51.9% to +76.5% | 7 | 7 | +34.1% | 0 |
| latest print Q4 2015 (2016-02-25 to 2016-04-22) | 9 | +67.9% | +55.6% to +76.0% | 9 | 9 | +36.3% | 0 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +97.0% | +80.4% to +111.3% | 13 | 13 | +61.6% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +106.2% | +85.8% to +121.8% | 13 | 13 | +76.6% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +65.2% | +36.6% to +89.6% | 10 | 10 | +65.2% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +54.5% to +163.2%

1y range 13.1 70.5 excess 2y 4.3 86.9

drawdown -25.8 -11.5

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +64.5% | +35.0% to +88.7% | 52 | 52 | +42.6% | 0 |
| FY16E €3.43 (2017-01-06 to 2017-02-17) | 7 | +53.6% | +35.0% to +74.1% | 7 | 7 | +50.6% | 0 |
| FY17E €3.43 (2017-02-23 to 2017-12-29) | 45 | +66.4% | +46.3% to +88.7% | 45 | 45 | +40.7% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | +53.6% | +35.0% to +74.1% | 7 | 7 | +50.6% | 0 |
| latest print Q4 2016 (2017-02-23 to 2017-04-21) | 9 | +68.8% | +63.2% to +72.4% | 9 | 9 | +42.4% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +67.6% | +56.1% to +88.7% | 13 | 13 | +40.3% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | +76.5% | +46.3% to +85.3% | 14 | 14 | +49.2% | 0 |
| latest print Q3 2017 (2017-11-01 to 2017-12-29) | 9 | +59.7% | +48.3% to +64.4% | 9 | 9 | +36.0% | 0 |

3y (52 dates with one): 9 of 52 cleared, 10 beat SPY; range -27.0% to +119.2%

1y range 0.1 54.1 excess 2y 19.6 64.1

drawdown -26.2 -26.2

landing (2014-2017) {'BULL': 207, 'BASE': 1}
