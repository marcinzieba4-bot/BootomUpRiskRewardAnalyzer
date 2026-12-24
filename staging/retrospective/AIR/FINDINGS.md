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

# AIR 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2018-2021 were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR 2018-2021"). The same limits apply as above: hypotheses for the live model, never inputs, and 209 overlapping weeks are far fewer independent
observations, here in effect one crash and one recovery. Tables: `python3 retro/generators/air/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share went from €85.60 (2018-01-05) to €139.00 (2020-01-24), fell to €49.31 (2020-05-15) and ended 2021 at €112.36. The models said RICH on 180 dates, CHEAP on 25 and FAIR on 4. From
March 2018 to the end of 2019 every two-year window ends in the pandemic, which nothing in those models could know.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| RICH, to 2020-03-06 | 110 | -14.3% | -45.6% to +67.5% | 8 | 8 | 102 |
| RICH, from 2020-06-05 | 70 | +31.0% | +16.0% to +78.1% | 32 | 70 | 0 |
| FAIR | 4 | +7.5% | +3.5% to +11.8% | 0 | 0 | 0 |
| CHEAP, 2020 | 12 | +94.4% | +39.3% to +124.3% | 12 | 9 | 12 |
| CHEAP, 2021 | 13 | +15.8% | +9.0% to +21.3% | 0 | 13 | 13 |
| all | 209 | +9.0% | -45.6% to +124.3% | 52 | 100 | 127 |

## Observations (hypotheses)

1. **RICH held on 102 of 110 dates before the crash and on none of 70 after it.** The first figure is mostly the pandemic, not the model: the same reading on the same grounds had failed on all 84 RICH dates of 2016 and 2017. The
   eight misses are the dates of January and February 2018, whose two years ended before March 2020.
2. **The old anchor did not mislead at the low.** €3.94, 2018's EPS, stood through both loss years. On 12 dates from 2020-03-13 to 2020-05-29 it made the share CHEAP at 12.5x to 18.9x, and all 12 cleared the hurdle (median +94.4%). An EPS near the year's own
   result would have hidden the best entries of the range. One crash is no proof: it worked because the business came back.
3. **It misled afterwards through the class, not the tier.** From June to November 2020, 22 dates read RICH while the tier said BUY. All 22 cleared the hurdle (median +52.4%). The class followed the signals of a stopped industry and a BASE of
   -55% or -27% a year; the tier compared BEAR with BULL. Hypothesis: when a quarter's growth is taken as the forward rate in a shutdown, the tier is the better guide. Test it elsewhere.
4. **The CHEAP dates of 2021 were a base effect, and they were the weakest entries of the year.** On 13 dates of July to October 2021, +70% against the lockdown quarter gave a BASE of €11.45 a share. The median return was +15.8%: the calls held and beat SPY, but none cleared the
   hurdle. The year's 32 dates at RICH and AVOID did better (median +23.9%). A rule against growth measured on a collapsed quarter looks sensible, but choosing it here for this reason would be tuning.
5. **Leaving out the loss years refused no date.** Seven or eight EPS years were left throughout. 2019 kept at a derived €3.06 would have turned 22 of the 25 CHEAP dates to FAIR or RICH, most of the best entries of 2020 among them.
6. **Scenarios:** 100 dates landed nearest BULL, 99 nearest BASE and 10 nearest BEAR.
7. **Over three years** no date of 2018 or 2019 cleared the hurdle; 42 of 53 dates of 2020 and 24 of 52 dates of 2021 did.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 50 | -31.2% | -45.6% to +67.5% | 8 | 8 | +7.6% | 42 |
| class FAIR, legacy tier WATCHLIST (2018-12-21 to 2018-12-28) | 2 | +11.8% | +6.1% to +11.8% | 0 | 0 | -2.3% | 0 |
| FY17E €3.43 (2018-01-05 to 2018-02-09) | 6 | +58.7% | +50.8% to +67.5% | 6 | 6 | +40.1% | 0 |
| FY18E €3.71 (2018-02-16 to 2018-12-28) | 46 | -31.4% | -45.6% to +39.2% | 2 | 2 | -2.3% | 42 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +58.7% | +50.8% to +67.5% | 6 | 6 | +40.1% | 0 |
| latest print Q4 2017 (2018-02-16 to 2018-04-20) | 10 | -24.0% | -40.0% to +39.2% | 2 | 2 | +30.1% | 8 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | -36.3% | -45.6% to -17.2% | 0 | 0 | +9.5% | 13 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | -31.4% | -41.8% to -28.1% | 0 | 0 | -8.7% | 14 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | -1.3% | -33.4% to +11.8% | 0 | 0 | -8.5% | 7 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -1.9% to +37.4%

1y range -0.6 61.1 excess 2y -64.3 40.3

drawdown -64.7 -26.2

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-01-04) | 1 | +7.5% | +7.5% to +7.5% | 0 | 0 | -6.2% | 0 |
| class FAIR, legacy tier AVOID (2019-01-11 to 2019-01-11) | 1 | +3.5% | +3.5% to +3.5% | 0 | 0 | -10.6% | 0 |
| class RICH, legacy tier AVOID (2019-01-18 to 2019-12-27) | 50 | -13.0% | -25.3% to -0.9% | 0 | 0 | -27.2% | 50 |
| FY18E €3.71 (2019-01-04 to 2019-02-08) | 6 | -0.9% | -16.2% to +7.5% | 0 | 0 | -16.5% | 4 |
| FY19E €3.94 (2019-02-15 to 2019-12-27) | 46 | -13.6% | -25.3% to -1.5% | 0 | 0 | -30.0% | 46 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | -0.9% | -16.2% to +7.5% | 0 | 0 | -16.5% | 4 |
| latest print Q4 2018 (2019-02-15 to 2019-04-26) | 11 | -14.0% | -16.9% to -8.4% | 0 | 0 | -35.5% | 11 |
| latest print Q1 2019 (2019-05-02 to 2019-07-26) | 13 | -14.1% | -21.2% to -6.0% | 0 | 0 | -31.5% | 13 |
| latest print Q2 2019 (2019-08-01 to 2019-10-25) | 13 | -8.3% | -12.5% to -1.5% | 0 | 0 | -24.1% | 13 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | -18.1% | -25.3% to -13.0% | 0 | 0 | -21.2% | 9 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -27.0% to +41.6%

1y range -59.2 59.4 excess 2y -76.7 -43.1

drawdown -64.7 -64.7

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-03-06) | 10 | -13.4% | -22.8% to +6.3% | 0 | 0 | -19.4% | 10 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-05-29) | 12 | +94.4% | +39.3% to +124.3% | 12 | 9 | +95.1% | 12 |
| class RICH, legacy tier ACCUMULATE (2020-06-05 to 2020-11-13) | 2 | +36.1% | +33.8% to +36.1% | 2 | 2 | +36.6% | 0 |
| class RICH, legacy tier BUY (2020-06-12 to 2020-11-06) | 22 | +52.4% | +35.9% to +78.1% | 22 | 22 | +63.8% | 0 |
| class RICH, legacy tier WATCHLIST (2020-11-20 to 2020-12-31) | 7 | +25.3% | +16.9% to +31.0% | 0 | 7 | +16.9% | 0 |
| FY19E €3.94 (2020-01-03 to 2020-02-07) | 6 | -14.6% | -22.8% to -12.3% | 0 | 0 | -21.2% | 6 |
| FY20E €3.94 (2020-02-14 to 2020-12-31) | 47 | +50.6% | -14.3% to +124.3% | 36 | 40 | +58.3% | 16 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | -14.6% | -22.8% to -12.3% | 0 | 0 | -21.2% | 6 |
| latest print Q4 2019 (2020-02-14 to 2020-04-24) | 11 | +57.8% | -14.3% to +124.3% | 7 | 4 | +60.6% | 11 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +59.7% | +36.1% to +118.7% | 13 | 13 | +70.5% | 5 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +50.6% | +35.9% to +71.6% | 13 | 13 | +56.6% | 0 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +28.1% | +16.9% to +78.1% | 3 | 10 | +18.5% | 0 |

3y (53 dates with one): 42 of 53 cleared, 43 beat SPY; range -16.8% to +156.3%

1y range -37.6 102.8 excess 2y -65.1 74.4

drawdown -64.7 -21.9

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-19) | 6 | +31.0% | +25.0% to +38.6% | 2 | 6 | +15.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-01-29 to 2021-01-29) | 1 | +42.0% | +42.0% to +42.0% | 1 | 1 | +27.1% | 0 |
| class RICH, legacy tier AVOID (2021-02-26 to 2021-12-31) | 32 | +23.9% | +16.0% to +43.5% | 5 | 32 | +10.0% | 0 |
| class CHEAP, legacy tier BUY (2021-07-30 to 2021-10-22) | 13 | +15.8% | +9.0% to +21.3% | 0 | 13 | +4.1% | 13 |
| FY20E €3.94 (2021-01-08 to 2021-02-12) | 6 | +31.0% | +25.0% to +42.0% | 2 | 6 | +17.2% | 0 |
| FY21E €3.94 (2021-02-19 to 2021-12-31) | 46 | +21.5% | +9.0% to +43.5% | 6 | 46 | +7.1% | 13 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +31.0% | +25.0% to +42.0% | 2 | 6 | +17.2% | 0 |
| latest print Q4 2020 (2021-02-19 to 2021-04-23) | 10 | +26.3% | +21.5% to +38.6% | 1 | 10 | +10.0% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +20.9% | +17.2% to +35.4% | 1 | 13 | +2.2% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +15.8% | +9.0% to +21.3% | 0 | 13 | +4.1% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +27.8% | +16.0% to +43.5% | 4 | 10 | +13.5% | 0 |

3y (52 dates with one): 24 of 52 cleared, 35 beat SPY; range +15.7% to +83.1%

1y range -22.5 33.9 excess 2y 9.4 39.4

drawdown -26.8 -26.8

landing (2018-2021) {'BULL': 100, 'BASE': 99, 'BEAR': 10}

# AIR 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 137 models of 2022-2026 were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR 2022-2026"). The same limits apply as above: hypotheses for the live model, never inputs. **122 of the range's 259 dates have no model** (GATE.md), and only the 41 dates of 2022 have a two-year result.
Closes to 2026-12-22 for the share and 2026-12-23 for SPY. Tables: `python3 retro/generators/air/findings_tables.py 2022,2025,2026`.

## What happened, in one paragraph

On built dates the share went from €117.70 (2022-01-07) to €88.89 (2022-09-30), stood at €160.00 when the series resumes (2025-02-21), reached €217.40 (2026-01-16) and closed at €199.48 on 2026-12-18. The models said RICH on 99 dates, CHEAP on
23 and FAIR on 15.

| Class | Dates scored | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP, 2022 | 12 | +51.0% | +29.9% to +65.8% | 11 | 8 | 11 |
| FAIR, 2022 | 11 | +56.6% | +38.9% to +68.1% | 11 | 10 | 1 |
| RICH, 2022 | 18 | +38.3% | +21.5% to +49.5% | 12 | 9 | 2 |
| all | 41 | +46.1% | +21.5% to +68.1% | 34 | 27 | 14 |

## Observations (hypotheses)

1. **2022 was a good year to buy whatever the class said.** Every date gained over two years and 34 of 41 cleared the hurdle. CHEAP held on 11 of 12 dates, but FAIR did slightly better, so the class ranked little.
2. **The new EPS did more than any signal.** 2021's €5.36 replaced 2018's €3.94 on 2022-02-23 and took the P/E from 30x to 20x in two weeks, with the share down 8%. The six RICH dates before it returned a median of +34.2%, the ten dates after it +56.9%.
3. **Class against tier, once more.** On 11 of the 12 RICH dates from 2022-07-29 to 2022-10-21 the tier said ACCUMULATE or BUY. The twelve returned a median of +43.0% in euros, though only three beat SPY. The class followed one quarter of -9.6%. The same pattern stands in the
   findings for 2020. Two episodes of one share are still few.
4. **RICH looks right so far on the dates of 2025.** 44 of them have a one-year result: a median of +9.4%, and only 4 beat SPY. Over six months 45 dates returned +10.0% (18 beat SPY). One year is not the horizon of the call; two-year results start in February 2027.
5. **The CHEAP dates of 2026 look like those of 2021:** they rest on one quarter's growth (+27.7%) carried forward two years, at 30x to 32x earnings. They have no result yet. They are the open test of the earlier hypothesis that such CHEAP readings are the weaker ones.
6. **What the gap hides.** From the last date before it (€100.92) to the first after it (€160.00) the share gained 59%. No model speaks for that stretch, so the range says nothing about how the method reads a long recovery.
7. **Scenarios:** 34 of the 41 scored dates landed nearest BULL and 7 nearest BASE.

## Tables

### 2022 (41 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-02-11) | 6 | +34.2% | +21.5% to +38.3% | 3 | 6 | +13.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-02-24 to 2022-05-27) | 8 | +56.7% | +38.9% to +61.3% | 8 | 8 | +26.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-03-04 to 2022-07-22) | 8 | +51.0% | +29.9% to +63.4% | 7 | 6 | +35.1% | 7 |
| class FAIR, legacy tier ACCUMULATE (2022-03-11 to 2022-04-08) | 2 | +68.1% | +54.6% to +68.1% | 2 | 2 | +31.8% | 0 |
| class CHEAP, legacy tier BUY (2022-06-17 to 2022-07-08) | 4 | +59.8% | +43.0% to +65.8% | 4 | 2 | +51.1% | 4 |
| class RICH, legacy tier ACCUMULATE (2022-07-29 to 2022-10-21) | 6 | +42.1% | +28.5% to +43.0% | 4 | 2 | +40.3% | 1 |
| class RICH, legacy tier WATCHLIST (2022-08-12 to 2022-08-12) | 1 | +27.6% | +27.6% to +27.6% | 0 | 0 | +31.6% | 1 |
| class RICH, legacy tier BUY (2022-09-09 to 2022-10-14) | 5 | +44.7% | +40.0% to +49.5% | 5 | 1 | +55.3% | 0 |
| class FAIR, legacy tier BUY (2022-09-30 to 2022-09-30) | 1 | +52.8% | +52.8% to +52.8% | 1 | 0 | +61.2% | 1 |
| FY21E €3.94 (2022-01-07 to 2022-02-11) | 6 | +34.2% | +21.5% to +38.3% | 3 | 6 | +13.5% | 0 |
| FY22E €5.36 (2022-02-24 to 2022-10-21) | 35 | +47.1% | +27.6% to +68.1% | 31 | 21 | +35.9% | 14 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +34.2% | +21.5% to +38.3% | 3 | 6 | +13.5% | 0 |
| latest print Q4 2021 (2022-02-24 to 2022-04-29) | 10 | +56.9% | +38.9% to +68.1% | 10 | 10 | +28.9% | 1 |
| latest print Q1 2022 (2022-05-06 to 2022-07-22) | 12 | +50.0% | +29.9% to +65.8% | 11 | 8 | +37.5% | 10 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +43.0% | +27.6% to +52.8% | 10 | 3 | +44.6% | 3 |
3y (41 dates with one): 32 of 41 cleared, 41 beat SPY; range +34.4% to +130.6%

1y range -2.8 45.1 excess 2y -22.5 49.3

drawdown -26.4 -20.3

### 2025 (45 dates) and 2026 (51 dates)

No two-year result yet.

# AIR across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py AIR` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 772 scored dates (2008-01-04 to 2022-10-21) overlap heavily:
they span about seven separate two-year periods, so small differences mean nothing. 868 dates have a model.

**These results are not complete: 122 weekly dates have no model**, for want of nine results releases (GATE.md): 2022-02-18 (€115.00), and every week from 2022-10-28 to 2025-02-14. Over that stretch the share went from
€110.00 to €168.52, between a lowest close of €107.36 (2022-11-28) and a highest of €171.60 (2024-03-27). No line below says how the method would have read those 27 months.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 211 | 203 (96%) | 82% | +60.2% | +34.6 | 90% |
| FAIR | 55 | 9 (16%) | 28% | +62.3% | +32.7 | 87% |
| RICH | 506 | 130 (26%) | 18% | +36.0% | +13.8 | 72% |
| All | 772 | 342 (44%) |  | +46.1% | +20.6 | 78% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 9.93-20.75 | 52/0/0 | +22.4% | +14.8 | 21 | 45 of 52 |
| 2009 | 8.86-16.40 | 53/0/0 | +75.0% | +40.0 | 53 | 53 of 53 |
| 2010 | 13.75-19.25 | 52/0/0 | +72.0% | +43.8 | 52 | 52 of 52 |
| 2011 | 19.15-24.83 | 9/0/43 | +105.8% | +70.8 | 52 | 9 of 52 |
| 2012 | 24.67-31.20 | 8/5/39 | +78.2% | +34.2 | 52 | 9 of 52 |
| 2013 | 30.80-56.24 | 0/9/44 | +42.1% | +10.2 | 36 | 8 of 53 |
| 2014 | 40.71-57.03 | 0/0/51 | +16.8% | +2.0 | 3 | 13 of 51 |
| 2015 | 41.53-67.95 | 0/6/47 | +30.0% | +6.4 | 25 | 12 of 53 |
| 2016 | 49.03-64.18 | 0/20/32 | +82.8% | +48.0 | 52 | 0 of 52 |
| 2017 | 63.06-87.77 | 0/0/52 | +64.5% | +41.0 | 52 | 0 of 52 |
| 2018 | 83.10-109.20 | 0/2/50 | -31.2% | -48.8 | 8 | 42 of 52 |
| 2019 | 85.12-136.40 | 0/2/50 | -12.8% | -61.5 | 0 | 50 of 52 |
| 2020 | 49.31-139.00 | 12/0/41 | +44.8% | +19.8 | 36 | 22 of 53 |
| 2021 | 83.20-116.90 | 13/0/39 | +23.1% | +18.6 | 8 | 13 of 52 |
| 2022 | 88.89-118.50 | 12/11/18 | +46.1% | +15.4 | 34 | 14 of 41 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 223 | +56.0% | +31.8 | 89% |
| tier ACCUMULATE | 29 | +52.8% | +21.2 | 79% |
| tier WATCHLIST | 65 | +56.6% | +27.8 | 91% |
| tier AVOID | 455 | +33.5% | +11.8 | 70% |
| price below the EPP floor | 134 | +61.8% | +36.6 | 91% |
| price above the EPP floor | 638 | +42.1% | +18.0 | 75% |
| CHEAP on the highest EPS of the history | 99 | +39.4% | +11.7 | 79% |
| CHEAP on a lower EPS | 112 | +74.4% | +46.7 | 100% |
| label holds in every robustness variant | 579 | +37.9% | +20.2 | 78% |
| label changes in some variant | 193 | +55.7% | +22.1 | 78% |

- **CHEAP was right on 96% of its dates, but calling every date CHEAP would have been right on 82%.** The share beat SPY or cleared the hurdle over most two-year periods, so the label adds 14 points. RICH was right on 26% against
  18%, and FAIR (16% against 28%) did worse than chance.
- **RICH was the label of a long rise.** It stood on 506 of 772 scored dates and returned a median of +36.0%. It held mainly on 2018 and 2019 dates (92 of its 130), whose two years end in or after the pandemic. No signal of those models pointed to that.
- **CHEAP on EPS below the record was right on all 112 dates** (median +74.4%), CHEAP on record EPS on 91 of 99 (+39.4%). But the 112 all
  lie in 2009 to 2012, one recovery from one trough; the best entries after it, the 12 CHEAP dates of 2020, stood on what was then the record EPS (€3.94).
- **Entry price and the share's own multiple ranked the returns best** (Spearman -0.55 for the price, -0.36 for the P/E percentile, -0.32 for the EPP gap), then Ratio B (-0.22) and the adjusted gap (+0.14). The proxy composite (-0.21) has the wrong
  sign and is wrong inside eight of fifteen years: good operating signals went with lower later returns. Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic.
- **The tiers rank only at the ends:** BUY returned a median of +56.0% and beat SPY on 89% of its dates, AVOID +33.5% and 70%. AVOID was no reason to stay out of this share.
- **Below the EPP floor 122 of 134 dates beat SPY** (above it 478 of 638), but almost all of them lie in 2008 to 2010, one episode, and two in 2020.
- **Labels that hold in every robustness variant** were right on 50% of dates, the others on 28%; the returns run the other way (+37.9% against +55.7%).
- **Weak points of the series itself:** the EPS has two seams (2003 to 2004, 2012 to 2013), four loss or charge years are out (2006, 2007, 2009, 2016) and two pandemic years (2019, 2020), so an old EPS stood for more than a year four times (2005's, 2008's, 2015's and 2018's).
- **The benchmark is SPY in dollars** against euro returns, so every comparison with it mixes in the exchange rate.
- **Not scored yet:** 96 dates from 2025-02-21. One year on, 44 RICH dates of 2025 returned a median of +9.4% and 4 beat SPY. The last date, 2026-12-18, reads RICH and AVOID at €199.48.
- **Hypotheses, to test elsewhere and never to fold into AIR's method:** (1) for a cyclical share, a low multiple of an EPS below its record is a better entry than a low multiple of record earnings; (2) RICH against its own ten years says little while
  earnings are growing out of a trough; (3) growth measured on a collapsed or weak quarter makes a poor forward rate, in either direction, and the tier is then the better guide.
