# SIE: findings (HINDSIGHT), 2008-2009 first, 2010-2013, 2014 and 2008-2014 as a whole below

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "SIE"). These are hypotheses
for the live model, to be tested on other tickers and periods. None may feed `retro/facts/SIE.json`, `retro/build_sie.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are
separate"). Tables: `python3 retro/generators/sie/findings_tables.py 2008` and `2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call held" is `call_check_2y`).
The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison. `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily:
105 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €103.30 (2008-01-04) to a weekly close of €38.49 on 2009-03-06 and ended 2009 at €64.21. Over two years, dividends in, the 52 dates of 2008 returned -33.5% to +121.8% and the 53
of 2009 +8.6% to +159.0%. 46 of the 105 cleared the 15%/yr hurdle (12 in 2008, 34 in 2009) and 91 beat SPY. The call check held on 86: 86 of the 100 CHEAP dates and none of the 5 RICH.

## Observations (hypotheses)

1. **The class did not time the entry; the legacy tier did better.** CHEAP on every date to November 2009 covers both the 34% loss from January 2008 and the 159% gain from March 2009. Within CHEAP, the
   tier BUY (60 dates) returned a median +30.7% in 2008 and +100.9% in 2009, ACCUMULATE (39 dates) +0.6% and +19.5%. 45 of the 46 dates that cleared the hurdle were BUY. With FY2001's €0.10 in the
   history the adjusted gap is positive everywhere, so Ratio B carried what information there was. Hypothesis: when one year makes a scenario absurd, rank by Ratio B, not by the gap.
2. **The first eleven CHEAP dates were wrong outright.** From 2008-01-04 to 03-14 the stock stood at 20-26x FY2007's record €3.99 and lagged SPY over two years. The first date the call held is
   2008-03-20, the model after the release on the project charges and a 16% fall in a week.
3. **Keeping FY2007's €3.99 after the FY2008 charges matched what followed.** The seven dates of 2008 after the Q4 release returned +84% to +122%. At the reported €1.90 most of them, and of the winter
   dates, would read RICH or FAIR. The exclusion was made on the one-off test before any outcome. It is a near case and one event, so it confirms nothing about the rule.
4. **RICH was wrong on 5 of 5 against SPY's return, right against the hurdle.** The December 2009 dates returned +20.4% to +27.9% over two years: above SPY, under the 32.2% hurdle. RICH came from BASE
   carrying the trough quarter's -7% forward two years.
5. **The company's outlook lagged.** "€8.0 to €8.5 billion" of Total Sectors profit was given on 2008-07-30, called "more ambitious" twice and replaced on 2009-04-29. No model used it: it is another measure.
6. **One cycle.** The range is one fall and one recovery. The best entries were the weeks of the highest realized volatility, which no signal here identifies.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -33.5% | -33.5% to -33.5% | 0 | 0 | -47.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-09-26) | 25 | +0.6% | -27.6% to +23.5% | 0 | 15 | -14.2% | 15 |
| class CHEAP, legacy tier BUY (2008-03-20 to 2008-12-23) | 26 | +30.7% | -4.6% to +121.8% | 12 | 26 | +14.8% | 26 |
| FY08E €3.99 (2008-01-04 to 2008-11-07) | 45 | +4.1% | -33.5% to +112.6% | 5 | 34 | -12.1% | 34 |
| FY09E €3.99 (2008-11-14 to 2008-12-23) | 7 | +97.6% | +83.8% to +121.8% | 7 | 7 | +56.1% | 7 |
| latest print Q4 FY07 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -33.5% to -23.9% | 0 | 0 | -43.9% | 0 |
| latest print Q1 FY08 (2008-01-25 to 2008-04-25) | 14 | -10.6% | -24.7% to +14.3% | 0 | 6 | -27.2% | 6 |
| latest print Q2 FY08 (2008-05-02 to 2008-07-25) | 13 | +5.1% | -4.6% to +11.1% | 0 | 13 | -10.9% | 13 |
| latest print Q3 FY08 (2008-07-31 to 2008-11-07) | 15 | +14.3% | -1.0% to +112.6% | 5 | 15 | +0.5% | 15 |
| latest print Q4 FY08 (2008-11-14 to 2008-12-23) | 7 | +97.6% | +83.8% to +121.8% | 7 | 7 | +56.1% | 7 |

3y (52 dates with one): 11 of 52 cleared, 50 beat SPY; range -6.1% to +99.8%

1y range -51.3 64.7 excess 2y -17.2 71.5

drawdown -65.7 -31.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-08-21) | 34 | +100.9% | +22.7% to +159.0% | 33 | 34 | +69.9% | 34 |
| class CHEAP, legacy tier ACCUMULATE (2009-08-28 to 2009-11-27) | 14 | +19.5% | +8.6% to +34.2% | 1 | 11 | +38.0% | 11 |
| class RICH, legacy tier AVOID (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |
| FY09E €3.99 (2009-01-02 to 2009-11-27) | 48 | +83.3% | +8.6% to +159.0% | 34 | 45 | +59.8% | 45 |
| FY10E €3.4 (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-23) | 4 | +118.2% | +72.8% to +129.1% | 4 | 4 | +76.8% | 4 |
| latest print Q1 FY09 (2009-01-28 to 2009-04-24) | 13 | +119.5% | +96.9% to +159.0% | 13 | 13 | +80.1% | 13 |
| latest print Q2 FY09 (2009-04-30 to 2009-07-24) | 13 | +90.1% | +73.3% to +113.2% | 13 | 13 | +65.8% | 13 |
| latest print Q3 FY09 (2009-07-31 to 2009-11-27) | 18 | +21.2% | +8.6% to +67.3% | 4 | 15 | +40.2% | 15 |
| latest print Q4 FY09 (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |

3y (53 dates with one): 18 of 53 cleared, 21 beat SPY; range +27.3% to +107.5%

1y range 18.5 79.4 excess 2y -6.4 69.3

drawdown -35.1 -12.2

# SIE 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight**, written after the 209 models of 2010-2013 were built, validated, firewalled, committed and pushed. The limits above hold here too: hypotheses only, SPY in dollars, overlapping weeks.

## What happened, in one paragraph

The share rose from €66.95 (2010-01-08) to a weekly close of €99.38 on 2011-04-01, fell to €64.85 on 2012-06-01 and ended 2013 at €99.29. Two-year returns, dividends and the OSRAM shares in, ran from -14.4% to +66.7%.
67 of the 209 dates cleared the 15%/yr hurdle and 26 beat SPY. The call check held on 125: 52 of 58 RICH, 7 of 10 FAIR, 66 of 141 CHEAP.

## Observations (hypotheses)

1. **RICH was the better label.** Its 58 dates returned a median +4.0% over two years and one cleared the hurdle. The six misses all date from January and February 2010.
2. **CHEAP was wrong for its first eight months.** On the 37 dates from 2010-11-12 to 2011-07-22 no call held. The model had just raised current-year EPS from €3.39 to €6.15 on the company's outlook
   and compared it with a ten-year median P/E of about 20x. The multiple fell instead. Hypothesis: for a cyclical company a low P/E on a sharply raised outlook deserves less weight than the same P/E on flat earnings.
3. **CHEAP worked when the outlook had just been cut.** The 13 dates after the cut of 2012-04-25 all cleared the hurdle (median +59.0%). So did the 8 dates after the Q4 FY2011 release (median +47.1%), at 8.9x to 9.7x earnings that held a €1.0 billion
   disposal gain. Even without the gain the class is the same.
4. **The tier separated 2013.** BUY returned a median +35.9%, ACCUMULATE +30.7%, WATCHLIST +14.5%, AVOID +2.5%.
5. **Bounds and words cost nothing in 2011-2012.** Reading "at least €7.5 billion" as a figure changes no class. At the end of 2013 the bound of "at least 15%" kept 9 dates RICH that a figure would call FAIR; they returned -4.3% to +6.1%.
6. **One company, about two cycles.** The dates of 2010-2013 hold only a handful of independent two-year periods.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-11-05) | 44 | +7.3% | -7.1% to +32.2% | 1 | 5 | +3.7% | 38 |
| class CHEAP, legacy tier BUY (2010-11-12 to 2010-12-30) | 8 | -4.3% | -7.0% to -1.2% | 0 | 0 | -18.2% | 0 |
| FY10E €3.4 (2010-01-08 to 2010-07-23) | 29 | +7.3% | -7.1% to +32.2% | 1 | 5 | +7.9% | 23 |
| FY10E €3.39 (2010-07-30 to 2010-11-05) | 15 | +6.7% | +0.1% to +12.1% | 0 | 0 | -5.6% | 15 |
| FY11E €6.15 (2010-11-12 to 2010-12-30) | 8 | -4.3% | -7.0% to -1.2% | 0 | 0 | -18.2% | 0 |
| latest print Q4 FY09 (2010-01-08 to 2010-01-22) | 3 | +20.1% | +20.1% to +27.1% | 0 | 3 | +26.1% | 0 |
| latest print Q1 FY10 (2010-01-27 to 2010-04-23) | 13 | +17.7% | +2.4% to +32.2% | 1 | 2 | +18.1% | 10 |
| latest print Q2 FY10 (2010-04-30 to 2010-07-23) | 13 | -1.5% | -7.1% to +7.3% | 0 | 0 | +2.6% | 13 |
| latest print Q3 FY10 (2010-07-30 to 2010-11-05) | 15 | +6.7% | +0.1% to +12.1% | 0 | 0 | -5.6% | 15 |
| latest print Q4 FY10 (2010-11-12 to 2010-12-30) | 8 | -4.3% | -7.0% to -1.2% | 0 | 0 | -18.2% | 0 |

3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range +13.3% to +40.4%

1y range -20.5 56.7 excess 2y -37.0 4.4

drawdown -36.5 -35.1

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | -1.3% | -14.4% to +55.8% | 17 | 0 | -14.9% | 17 |
| FY11E €6.15 (2011-01-07 to 2011-01-21) | 3 | -2.3% | -3.4% to -0.4% | 0 | 0 | -18.5% | 0 |
| FY11E €6.14 (2011-01-26 to 2011-04-29) | 14 | -9.5% | -14.4% to -0.4% | 0 | 0 | -21.0% | 0 |
| FY11E €6.12 (2011-05-05 to 2011-11-04) | 27 | +21.8% | -11.2% to +50.4% | 9 | 0 | +5.1% | 9 |
| FY12E €7.73 (2011-11-11 to 2011-12-30) | 8 | +47.1% | +38.6% to +55.8% | 8 | 0 | +16.9% | 8 |
| latest print Q4 FY10 (2011-01-07 to 2011-01-21) | 3 | -2.3% | -3.4% to -0.4% | 0 | 0 | -18.5% | 0 |
| latest print Q1 FY11 (2011-01-26 to 2011-04-29) | 14 | -9.5% | -14.4% to -0.4% | 0 | 0 | -21.0% | 0 |
| latest print Q2 FY11 (2011-05-05 to 2011-07-22) | 12 | -5.1% | -11.2% to -0.9% | 0 | 0 | -15.2% | 0 |
| latest print Q3 FY11 (2011-07-29 to 2011-11-04) | 15 | +34.0% | -1.5% to +50.4% | 9 | 0 | +13.9% | 9 |
| latest print Q4 FY11 (2011-11-11 to 2011-12-30) | 8 | +47.1% | +38.6% to +55.8% | 8 | 0 | +16.9% | 8 |

3y (52 dates with one): 8 of 52 cleared, 0 beat SPY; range +8.2% to +69.8%

1y range -27.1 25.4 excess 2y -40.1 -0.6

drawdown -36.5 -20.9

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-11-30) | 48 | +39.8% | +18.8% to +66.7% | 37 | 19 | +27.1% | 37 |
| class CHEAP, legacy tier ACCUMULATE (2012-12-07 to 2012-12-28) | 4 | +26.2% | +22.3% to +28.3% | 0 | 0 | +18.9% | 0 |
| FY12E €7.73 (2012-01-06 to 2012-04-20) | 16 | +40.6% | +25.0% to +50.9% | 15 | 7 | +19.1% | 15 |
| FY12E €6.04 (2012-04-26 to 2012-07-20) | 13 | +59.0% | +46.8% to +66.7% | 13 | 11 | +41.5% | 13 |
| FY12E €6.03 (2012-07-27 to 2012-11-02) | 15 | +33.4% | +18.8% to +52.6% | 9 | 1 | +27.1% | 9 |
| FY13E €5.45 (2012-11-09 to 2012-12-28) | 8 | +27.2% | +21.6% to +31.7% | 0 | 0 | +22.9% | 0 |
| latest print Q4 FY11 (2012-01-06 to 2012-01-20) | 3 | +42.4% | +40.4% to +42.6% | 3 | 0 | +13.6% | 3 |
| latest print Q1 FY12 (2012-01-25 to 2012-04-20) | 13 | +39.8% | +25.0% to +50.9% | 12 | 7 | +19.1% | 12 |
| latest print Q2 FY12 (2012-04-26 to 2012-07-20) | 13 | +59.0% | +46.8% to +66.7% | 13 | 11 | +41.5% | 13 |
| latest print Q3 FY12 (2012-07-27 to 2012-11-02) | 15 | +33.4% | +18.8% to +52.6% | 9 | 1 | +27.1% | 9 |
| latest print Q4 FY12 (2012-11-09 to 2012-12-28) | 8 | +27.2% | +21.6% to +31.7% | 0 | 0 | +22.9% | 0 |

3y (52 dates with one): 19 of 52 cleared, 4 beat SPY; range +16.7% to +67.7%

1y range 7.3 34.2 excess 2y -30.7 14.7

drawdown -20.9 -12.5

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2013-01-04 to 2013-07-26) | 16 | +30.7% | +21.4% to +35.6% | 2 | 0 | +19.0% | 2 |
| class CHEAP, legacy tier BUY (2013-01-24 to 2013-07-05) | 13 | +35.9% | +28.3% to +42.7% | 10 | 2 | +24.3% | 10 |
| class FAIR, legacy tier ACCUMULATE (2013-07-19 to 2013-07-19) | 1 | +21.9% | +21.9% to +21.9% | 0 | 0 | +13.5% | 1 |
| class FAIR, legacy tier WATCHLIST (2013-08-01 to 2013-09-27) | 9 | +14.5% | -3.9% to +26.3% | 0 | 0 | +12.2% | 6 |
| class RICH, legacy tier AVOID (2013-10-04 to 2013-12-30) | 14 | +2.5% | -5.6% to +6.1% | 0 | 0 | -0.8% | 14 |
| FY13E €5.45 (2013-01-04 to 2013-01-18) | 3 | +22.5% | +21.4% to +26.3% | 0 | 0 | +16.2% | 0 |
| FY13E €5.62 (2013-01-24 to 2013-04-26) | 14 | +35.9% | +27.6% to +42.7% | 9 | 2 | +21.6% | 9 |
| FY13E €5.33 (2013-05-03 to 2013-07-26) | 13 | +30.7% | +21.9% to +34.8% | 3 | 0 | +21.4% | 4 |
| FY13E €4.74 (2013-08-01 to 2013-11-01) | 14 | +5.6% | -5.6% to +26.3% | 0 | 0 | +8.6% | 11 |
| FY14E €4.8 (2013-11-08 to 2013-12-30) | 9 | +2.5% | -4.3% to +6.1% | 0 | 0 | -3.1% | 9 |
| latest print Q4 FY12 (2013-01-04 to 2013-01-18) | 3 | +22.5% | +21.4% to +26.3% | 0 | 0 | +16.2% | 0 |
| latest print Q1 FY13 (2013-01-24 to 2013-04-26) | 14 | +35.9% | +27.6% to +42.7% | 9 | 2 | +21.6% | 9 |
| latest print Q2 FY13 (2013-05-03 to 2013-07-26) | 13 | +30.7% | +21.9% to +34.8% | 3 | 0 | +21.4% | 4 |
| latest print Q3 FY13 (2013-08-01 to 2013-11-01) | 14 | +5.6% | -5.6% to +26.3% | 0 | 0 | +8.6% | 11 |
| latest print Q4 FY13 (2013-11-08 to 2013-12-30) | 9 | +2.5% | -4.3% to +6.1% | 0 | 0 | -3.1% | 9 |

3y (53 dates with one): 0 of 53 cleared, 8 beat SPY; range +12.8% to +47.7%

1y range -5.4 37.9 excess 2y -25.7 4.1

drawdown -25.8 -18.8

# SIE 2014: findings (HINDSIGHT)

**Everything below is hindsight**, written after the 29 models of 2014 were built, validated, firewalled, committed and pushed. The limits above hold here too: hypotheses only, SPY in dollars, overlapping weeks.
August 2014 to 2017 has no models and so no outcomes (`GATE.md`).

## What happened, in one paragraph

The share stood between €90.62 and €100.55 on every date. Over two years, dividends in, the 29 dates returned -12.5% to +9.9%. None cleared the 15%/yr hurdle and none beat SPY. The call check held on all 29 RICH dates.

## Observations (hypotheses)

1. **RICH held every time, but this is close to one observation.** All 29 dates share one class, one EPS and seven months, and their two-year windows overlap almost fully.
2. **The class rests on one reading.** With the company's "at least 15%" taken as a figure (€5.84 instead of €4.80), 28 of the dates would read FAIR and one CHEAP. That the bound reading fits the outcome is no evidence for the rule.
3. **The horizon mattered.** Over three years 26 of the 29 dates beat SPY and one cleared the hurdle (+25.5% to +52.1%). RICH described the first two years only.
4. **Better margins did not lift the return.** The segment margin rose by more than 130 bp on the year in both releases, while comparable revenue moved by -1% and +1%.

## Tables

### 2014 (29 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-07-25) | 29 | +1.1% | -12.5% to +9.9% | 0 | 0 | -6.2% | 29 |
| FY14E €4.8 (2014-01-10 to 2014-07-25) | 29 | +1.1% | -12.5% to +9.9% | 0 | 0 | -6.2% | 29 |
| latest print Q4 FY13 (2014-01-10 to 2014-01-24) | 3 | -8.3% | -12.5% to -7.0% | 0 | 0 | -4.5% | 3 |
| latest print Q1 FY14 (2014-01-29 to 2014-05-02) | 14 | +0.1% | -8.0% to +8.1% | 0 | 0 | -4.1% | 14 |
| latest print Q2 FY14 (2014-05-08 to 2014-07-25) | 12 | +4.1% | -1.9% to +9.9% | 0 | 0 | -6.6% | 12 |

3y (29 dates with one): 1 of 29 cleared, 26 beat SPY; range +25.5% to +52.1%

1y range -3.7 17.7 excess 2y -19.1 -3.9

worst drawdown -25.8 on every date

# SIE across 2008-2014 (HINDSIGHT)

**Everything below is hindsight:** labels, never inputs to any model, fact sheet or rule. `python3 retro/tools/all_years_summary.py SIE` prints the numbers, `--check` proves the tables. SPY is in dollars, the share in euros.

**What is missing.** The series has 343 weekly dates, 2008-01-04 to 2014-07-25, none refused before that day. **It stops there:** no source that this archive may use holds the company's releases from Q3 FY2014 on (`GATE.md`). Nothing below says anything about Siemens after July 2014, except the prices that score the last dates.

**The calls beat a coin, the share did not beat the index.** 240 of 343 were right (70%), but only 117 dates beat SPY (34%).

- **CHEAP** was right on 152 of 241 dates (63%), where CHEAP on every date would have been right on 47%. Its median return was +30.8%, 2.4 points behind SPY. The weak year is 2011: 52 CHEAP dates, 17 right, none ahead of SPY.
- **RICH** was right on 81 of 92 (88%, against 52% for every date), with a median of +3.5%. 73 of the 92 stand in two stretches, 2010 and the first half of 2014.
- **FAIR** has 10 dates, all in 2013: too few to judge.

**What ranked the returns.** A lower entry price, P/E percentile, distance to the EPP floor and Ratio B each went with a better return in all seven years. The proxy composite, the reading of the business itself, had the right sign in 3 and the wrong one in 4. Hypothesis: for this stock the price paid carried
the information, not the state of the business.

**The panic floor worked in the crisis, less so later.** The price stood below the EPP floor on 121 dates, and 104 of the calls on them were right. In 2008-2009, 52 of 54 beat SPY; from 2010 on, 19 of 67 did.

**Robustness hardly helped.** Labels that held in every variant were right on 72%, those that changed in some variant on 68%.

**What to take from it (hypotheses, to be tested elsewhere):** treat a price under the EPP floor in a market-wide fall as the strongest entry signal here; take RICH as a warning about the next two years, not longer (over three years 26 of the 29 dates of 2014 beat SPY). Seven years hold about one crisis, one recovery and
one flat stretch, not 343 observations.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 241 | 152 (63%) | 47% | +30.8% | -2.4 | 44% |
| FAIR | 10 | 7 (70%) | 50% | +16.6% | -8.9 | 0% |
| RICH | 92 | 81 (88%) | 52% | +3.5% | -14.9 | 11% |
| All | 343 | 240 (70%) |  | +20.1% | -6.3 | 34% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 39.98-103.30 | 52/0/0 | +8.4% | +20.1 | 12 | 41 of 52 |
| 2009 | 38.49-66.56 | 48/0/5 | +77.0% | +34.2 | 34 | 45 of 53 |
| 2010 | 61.67-94.78 | 8/0/44 | +3.0% | -23.0 | 1 | 38 of 52 |
| 2011 | 64.96-99.38 | 52/0/0 | -1.4% | -25.6 | 17 | 17 of 52 |
| 2012 | 64.85-82.47 | 52/0/0 | +38.8% | -3.5 | 37 | 37 of 52 |
| 2013 | 76.14-100.25 | 29/10/14 | +24.8% | -8.2 | 12 | 33 of 53 |
| 2014 | 90.62-100.55 | 0/0/29 | +1.1% | -11.3 | 0 | 29 of 29 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 181 | +37.3% | -2.8 | 45% |
| tier ACCUMULATE | 60 | +18.9% | -2.3 | 43% |
| tier WATCHLIST | 10 | +10.2% | -11.8 | 0% |
| tier AVOID | 92 | +3.5% | -14.9 | 11% |
| price below the EPP floor | 121 | +47.7% | +6.7 | 59% |
| price above the EPP floor | 222 | +4.2% | -12.4 | 21% |
| CHEAP on the highest EPS of the history | 176 | +22.8% | +1.5 | 53% |
| CHEAP on a lower EPS | 65 | +32.9% | -5.0 | 22% |
| label holds in every robustness variant | 185 | +34.2% | -3.6 | 44% |
| label changes in some variant | 158 | +8.6% | -8.1 | 22% |
