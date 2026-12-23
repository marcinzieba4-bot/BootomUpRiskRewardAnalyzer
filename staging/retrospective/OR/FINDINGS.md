# OR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "OR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/OR.json`, `retro/build_or.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/or/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one recovery, not 105 observations.

## What happened, in one paragraph

The share fell from €95.14 (2008-01-04) to €46.96 (2009-03-06) and ended 2009 at €78.00. The models said CHEAP on 101 of 105 dates and BUY on all.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|
| CHEAP | 101 | +24.9% | -7.1% to +82.3% | 74 | 89 |
| FAIR | 1 | +6.5% | | 0 | 1 |
| RICH | 3 | +6.7% | -13.1% to +7.7% | 1 | 2 |
| every date | 105 | +23.0% | -13.1% to +82.3% | 75 | 92 |

## Observations (hypotheses)

1. **CHEAP "held" mostly because it was said almost always.** Its median beats that of every date by 2 points. The class carried next to no
   timing information; the price paid did the work.
2. **"Held" is a weak word for the early dates.** The 14 CHEAP dates from 2008-01-11 to 2008-04-11 returned a median -1.1% over two years. They
   count as held because SPY did worse. The 44 dates from 2008-10-10 to 2009-08-07 returned +33.4% to +82.3% and all cleared the 15% a year hurdle.
3. **The failures sit at the end.** All 12 CHEAP calls that did not hold fall between 2009-08-28 and 2009-12-18, after the share rose 13% in the week
   of the half-year results (€61.38 to €69.50). The multiple was still low in its ten-year range (about 20x against 26x), because the range starts with
   the 30x to 61x of 2000-2002. Hypothesis: a median that rests on one old valuation regime calls a stock cheap too long. The offline runs (a three- or five-year window
   moves 22 to 23 classes to RICH or FAIR) are the place to test it, on other tickers; choosing a window by this result would be tuning.
4. **The sales objective was cut twice before the fourth-quarter fall** (6-8% to 6% in July 2008, to about 4% in October). BASE followed it by rule,
   but the classes would be the same without the objectives (offline run): the low multiple decided them.
5. **The first drawdown was deep for a "resilient" business:** as much as 51% below the entry price, though EPS before non-recurrent items rose in 2007 and
   2008. The loss came from the multiple (31.9x to 13.5x), not from profit.
6. **Scenarios sat too high:** 58 dates landed nearest BASE and 47 nearest BEAR, none nearest BULL or XBULL. BULL and XBULL use P/Es of about 36x to 46x, set by 2000-2002.
7. **The missing H1 2008 release did not matter here** (no class moves), nor did the 2004 accounting seam beyond 3 classes.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -13.1% | -13.1% to -13.1% | 0 | 1 | -36.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-24) | 51 | +14.1% | -7.1% to +50.8% | 13 | 46 | +3.6% | 51 |
| FY07E €2.98 (2008-01-04 to 2008-02-08) | 6 | -4.2% | -13.1% to -3.2% | 0 | 6 | -25.7% | 5 |
| FY08E €3.36 (2008-02-14 to 2008-12-24) | 46 | +17.9% | -4.3% to +50.8% | 13 | 41 | +6.2% | 46 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -7.1% | -13.1% to -3.2% | 0 | 3 | -30.2% | 2 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +0.4% | -4.9% to +6.9% | 0 | 12 | -18.3% | 12 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | +8.7% | -1.6% to +32.8% | 1 | 13 | -8.5% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-24) | 15 | +23.0% | +12.5% to +43.5% | 3 | 14 | +11.8% | 15 |
| latest print Q3 2008 (2008-10-31 to 2008-12-24) | 9 | +43.9% | +37.6% to +50.8% | 9 | 5 | +29.4% | 9 |

3y (52 dates with one): 0 of 52 cleared, 39 beat SPY; range -6.1% to +44.4%

1y range -37.0 31.0 excess 2y -6.2 43.3

drawdown -51.4 -27.8

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-18) | 50 | +59.3% | +7.6% to +82.3% | 34 | 28 | +48.5% | 38 |
| class FAIR, legacy tier BUY (2009-12-04 to 2009-12-04) | 1 | +6.5% | +6.5% to +6.5% | 0 | 0 | +6.3% | 1 |
| class RICH, legacy tier BUY (2009-12-24 to 2009-12-31) | 2 | +7.7% | +6.7% to +7.7% | 0 | 0 | +5.0% | 2 |
| FY08E €3.36 (2009-01-02 to 2009-02-13) | 7 | +65.9% | +34.1% to +72.0% | 7 | 4 | +49.9% | 7 |
| FY09E €3.49 (2009-02-17 to 2009-12-31) | 46 | +56.3% | +6.5% to +82.3% | 27 | 24 | +46.2% | 34 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +65.9% | +34.1% to +72.0% | 7 | 4 | +49.9% | 7 |
| latest print Q4 2008 (2009-02-17 to 2009-04-30) | 11 | +65.3% | +61.1% to +82.3% | 11 | 4 | +58.1% | 11 |
| latest print Q1 2009 (2009-05-07 to 2009-07-24) | 12 | +61.5% | +56.3% to +81.6% | 12 | 12 | +54.8% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-30) | 14 | +19.7% | +10.8% to +43.6% | 4 | 8 | +24.6% | 8 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +9.5% | +6.5% to +15.8% | 0 | 0 | +11.5% | 3 |

3y (53 dates with one): 38 of 53 cleared, 42 beat SPY; range +33.1% to +92.9%

1y range 10.0 71.8 excess 2y -16.3 24.4

drawdown -27.8 -13.1

landing {'BEAR': 47, 'BASE': 58}

# OR 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "OR 2010-2013"). Same rules
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/or/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share went from €77.69 (2010-01-08) to €127.70 (2013-12-31). EPS before non-recurrent items grew from €3.42 (2009) to €4.91 (2012), and the multiple went from 22.3x to 26.0x with a low of
17.8x in September 2011. Every one of the 209 dates had a positive two-year return in euros.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 117 | +43.3% | +10.4% to +86.3% | 78 | 73 | 92 |
| FAIR | 6 | +17.5% | +8.7% to +37.2% | 1 | 1 | 4 |
| RICH | 86 | +34.6% | +7.3% to +49.5% | 52 | 42 | 23 |
| every date | 209 | +35.9% | +7.3% to +86.3% | 131 | 116 | 119 |

## Observations (hypotheses)

1. **CHEAP was worth something here, but the gap is one stretch.** Its median beats that of every date by 7 points. The 61 dates from 2011-02-11 to 2012-04-05 all held and returned +30% to +86%.
   The 38 CHEAP dates of 2010 returned a median +22.9%, and 25 of them trailed SPY.
2. **RICH was mostly wrong in euros.** It held on 23 of 86 dates. The 50 AVOID dates returned a median +35.9%, and 34 of them cleared 15% a year. A steady compounder went on growing into its multiple,
   and a 79th to 92nd percentile P/E did not stop it. Hypothesis: for this kind of company RICH says "less upside than before", not "avoid"; test it on other DURABLE tickers.
3. **The three-year view is kinder to RICH.** None of the 53 dates of 2013 cleared 15% a year over three years, though 33 of the 49 AVOID dates did over two. The warning was early.
4. **The tiers did not rank returns.** BUY's median is +44.9%, ACCUMULATE's +29.0%, WATCHLIST's +34.3% and AVOID's +35.9%.
5. **The scenarios sat too low this time.** 93 dates landed nearest BULL, 45 nearest XBULL, 71 nearest BASE and none nearest BEAR; in 2008-2009 none landed nearest BULL or XBULL. BASE rests on one quarter's like-for-like
   growth (+0.8% to +7.4%), while EPS grew 13% a year over 2009-2012.
6. **The long window helped, the opposite of 2008-2009.** A three- or five-year window would have turned 93 to 123 classes, nearly all CHEAP ones to RICH, on dates that did well. Two ranges
   that disagree are a reason not to tune the window on this ticker.
7. **Little pain on the way:** the worst fall below any entry price within two years was 21.1%, against 51.4% for 2008-2009.
8. **These are few independent cases.** Weekly dates overlap; the range is about one rerating and one rise. The excess returns also carry the euro-dollar rate.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2010-01-08 to 2010-07-23) | 4 | +10.5% | +8.7% to +17.5% | 0 | 0 | +5.6% | 2 |
| class RICH, legacy tier BUY (2010-01-15 to 2010-04-16) | 10 | +18.0% | +7.3% to +21.3% | 0 | 1 | +3.7% | 9 |
| class CHEAP, legacy tier BUY (2010-01-29 to 2010-10-08) | 25 | +22.9% | +10.4% to +38.8% | 3 | 5 | +6.4% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2010-09-24 to 2010-12-30) | 13 | +21.5% | +18.9% to +28.8% | 0 | 8 | +6.0% | 8 |
| FY09E €3.49 (2010-01-08 to 2010-02-12) | 6 | +10.4% | +7.3% to +16.8% | 0 | 0 | +5.9% | 2 |
| FY10E €3.42 (2010-02-16 to 2010-12-30) | 46 | +21.3% | +12.4% to +38.8% | 3 | 14 | +5.8% | 23 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +10.4% | +7.3% to +16.8% | 0 | 0 | +5.9% | 2 |
| latest print Q4 2009 (2010-02-16 to 2010-04-16) | 9 | +18.0% | +15.9% to +21.3% | 0 | 1 | +3.6% | 8 |
| latest print Q1 2010 (2010-04-23 to 2010-07-09) | 12 | +22.8% | +12.4% to +30.4% | 0 | 3 | +6.3% | 3 |
| latest print Q2 2010 (2010-07-13 to 2010-10-15) | 14 | +25.7% | +15.4% to +38.8% | 3 | 2 | +5.6% | 4 |
| latest print Q3 2010 (2010-10-22 to 2010-12-30) | 11 | +25.3% | +18.9% to +28.8% | 0 | 8 | +7.5% | 8 |

3y (52 dates with one): 45 of 52 cleared, 45 beat SPY; range +41.3% to +93.5%

1y range -13.1 23.5 excess 2y -18.3 12.9

drawdown -21.1 -21.1

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-01-28) | 4 | +33.8% | +29.0% to +37.3% | 2 | 4 | +13.7% | 4 |
| class FAIR, legacy tier WATCHLIST (2011-02-04 to 2011-02-04) | 1 | +26.6% | +26.6% to +26.6% | 0 | 1 | +8.2% | 1 |
| class CHEAP, legacy tier BUY (2011-02-11 to 2011-12-30) | 47 | +62.2% | +30.4% to +86.3% | 46 | 47 | +32.5% | 47 |
| FY10E €3.42 (2011-01-07 to 2011-02-04) | 5 | +31.4% | +26.6% to +37.3% | 2 | 5 | +12.2% | 5 |
| FY11E €4.01 (2011-02-11 to 2011-12-30) | 47 | +62.2% | +30.4% to +86.3% | 46 | 47 | +32.5% | 47 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +31.4% | +26.6% to +37.3% | 2 | 5 | +12.2% | 5 |
| latest print Q4 2010 (2011-02-11 to 2011-04-15) | 10 | +51.5% | +30.4% to +59.9% | 9 | 10 | +21.0% | 10 |
| latest print Q1 2011 (2011-04-20 to 2011-07-08) | 12 | +56.9% | +45.4% to +62.4% | 12 | 12 | +23.4% | 12 |
| latest print Q2 2011 (2011-07-13 to 2011-11-04) | 17 | +68.0% | +53.9% to +86.3% | 17 | 17 | +49.9% | 17 |
| latest print Q3 2011 (2011-11-08 to 2011-12-30) | 8 | +64.2% | +62.5% to +72.1% | 8 | 8 | +54.9% | 8 |

3y (52 dates with one): 42 of 52 cleared, 39 beat SPY; range +42.9% to +88.7%

1y range -5.5 41.8 excess 2y 8.3 38.1

drawdown -21.1 -11.5

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-07-13) | 28 | +44.9% | +32.1% to +63.8% | 27 | 9 | +40.4% | 27 |
| class FAIR, legacy tier ACCUMULATE (2012-07-20 to 2012-07-20) | 1 | +37.2% | +37.2% to +37.2% | 1 | 0 | +29.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2012-07-27 to 2012-11-16) | 11 | +34.3% | +27.2% to +38.4% | 9 | 0 | +28.0% | 2 |
| class RICH, legacy tier WATCHLIST (2012-08-03 to 2012-12-28) | 11 | +29.4% | +22.9% to +37.0% | 5 | 0 | +23.2% | 6 |
| class RICH, legacy tier AVOID (2012-12-21 to 2012-12-21) | 1 | +34.8% | +34.8% to +34.8% | 1 | 0 | +18.7% | 0 |
| FY11E €4.01 (2012-01-06 to 2012-02-10) | 6 | +58.9% | +53.7% to +63.8% | 6 | 6 | +53.9% | 6 |
| FY12E €4.32 (2012-02-14 to 2012-12-28) | 46 | +35.9% | +22.9% to +50.9% | 37 | 3 | +29.8% | 30 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +58.9% | +53.7% to +63.8% | 6 | 6 | +53.9% | 6 |
| latest print Q4 2011 (2012-02-14 to 2012-04-05) | 8 | +41.0% | +34.3% to +50.2% | 8 | 3 | +42.5% | 8 |
| latest print Q1 2012 (2012-04-13 to 2012-07-20) | 15 | +42.6% | +32.1% to +50.9% | 14 | 0 | +36.6% | 14 |
| latest print Q2 2012 (2012-07-27 to 2012-11-02) | 15 | +30.8% | +22.9% to +35.9% | 7 | 0 | +27.1% | 8 |
| latest print Q3 2012 (2012-11-07 to 2012-12-28) | 8 | +36.6% | +32.7% to +38.4% | 8 | 0 | +19.8% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +53.5% to +104.7%

1y range 20.2 49.9 excess 2y -18.1 25.0

drawdown -15.7 -11.5

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 49 | +35.9% | +17.4% to +49.5% | 33 | 38 | +18.1% | 6 |
| class RICH, legacy tier WATCHLIST (2013-01-11 to 2013-03-01) | 4 | +45.0% | +37.4% to +45.2% | 4 | 3 | +15.1% | 0 |
| FY12E €4.32 (2013-01-04 to 2013-02-08) | 6 | +44.4% | +34.6% to +49.5% | 6 | 3 | +18.1% | 0 |
| FY13E €4.91 (2013-02-12 to 2013-12-31) | 47 | +35.9% | +17.4% to +48.8% | 31 | 38 | +17.4% | 6 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +44.4% | +34.6% to +49.5% | 6 | 3 | +18.1% | 0 |
| latest print Q4 2012 (2013-02-12 to 2013-04-12) | 9 | +45.2% | +43.0% to +48.8% | 9 | 9 | +10.7% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +35.4% | +28.6% to +43.3% | 9 | 7 | +9.3% | 3 |
| latest print Q2 2013 (2013-07-17 to 2013-10-25) | 15 | +32.4% | +17.4% to +43.1% | 8 | 12 | +20.8% | 3 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +35.8% | +27.3% to +41.3% | 5 | 10 | +28.5% | 0 |

3y (53 dates with one): 0 of 53 cleared, 41 beat SPY; range +23.1% to +50.4%

1y range -4.9 22.0 excess 2y -10.7 21.2

drawdown -19.7 -12.0

# OR 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "OR 2014-2017"). Same rules
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/or/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share went from €126.55 (2014-01-03) to €184.95 (2017-12-29). EPS before non-recurrent items grew from €4.91 (2012) to €6.41 (2016, without The Body Shop), and the multiple went from 25.8x to 28.9x with a
low of 22.5x in March 2014 and a high of 33.5x in April 2015. The models said RICH on all 209 dates, and every one had a positive two-year return in euros.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|---:|
| AVOID | 182 | +27.3% | +3.1% to +47.9% | 57 | 91 | 90 |
| WATCHLIST | 23 | +35.0% | +21.7% to +46.0% | 15 | 20 | 3 |
| ACCUMULATE | 4 | +39.6% | +34.5% to +40.0% | 4 | 4 | 0 |
| every date (all RICH) | 209 | +28.2% | +3.1% to +47.9% | 76 | 115 | 93 |

## Observations (hypotheses)

1. **RICH held on 93 of 209 dates, and only when the multiple was stretched further.** It held on 49 of 53 dates in 2015 and 43 of 52 in 2016, on none in 2014 and on one in 2017. Together with 2010-2013 (23 of 86) the
   label was right less than half the time on this company. "RICH" meant a slower return, never a loss over two years.
2. **Inside RICH only the highest multiples did worse.** Two-year returns by quarter of the multiple:

   | P/E on the standing EPS | Dates | Median 2-yr return | Range |
   |---|---:|---:|---|
   | 22.5x to 25.5x | 52 | +35.0% | +14.0% to +46.0% |
   | 25.5x to 27.6x | 52 | +28.6% | +13.7% to +45.7% |
   | 27.6x to 29.2x | 52 | +33.7% | +17.6% to +47.9% |
   | 29.2x to 33.5x | 53 | +15.0% | +3.1% to +40.2% |

   The first three quarters look alike; the top one, mostly 2015, returned half as much. The class can't show this, because every date has the same one. Hypothesis: where a class is constant for years, only an
   extreme distance above the median carries information; test it on other DURABLE tickers.
3. **The tiers ranked in the right order this time** (ACCUMULATE, WATCHLIST, AVOID), unlike 2010-2013, but 27 of the 209 dates outside AVOID is a thin sample, and nearly all sit in 2014.
4. **The spring of 2015 is the one warning that paid.** The 27 dates from 2015-02-13 to 2015-08-14 returned a median +11.6% over two years and none cleared the hurdle; the multiple was 29x to 33.5x after a rise
   that came with the weak euro (reported sales +14%, like-for-like +4%).
5. **The scenarios sat far too low.** 173 dates landed nearest XBULL and 36 nearest BULL, none nearest BASE or BEAR. The share kept a P/E above its own ten-year 90th percentile, which the
   frozen percentiles treat as unlikely to last.
6. **EPS as reported would have misled.** It turns 45 dates from February 2015 to February 2016 to FAIR or CHEAP on the 2014 gain on Galderma, just where returns were lowest.
7. **The restatements did not matter to the class,** nor did the choice of basis for The Body Shop.
8. **Few independent cases.** Weekly dates overlap; the range is one long rerating with a pause in 2015-2016. The excess returns carry the euro-dollar rate.

## Tables

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-24) | 28 | +30.4% | +18.5% to +42.1% | 13 | 28 | +26.1% | 0 |
| class RICH, legacy tier WATCHLIST (2014-02-11 to 2014-11-04) | 20 | +38.6% | +21.7% to +46.0% | 15 | 20 | +32.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-03-14 to 2014-04-11) | 4 | +39.6% | +34.5% to +40.0% | 4 | 4 | +39.2% | 0 |
| FY13E €4.91 (2014-01-03 to 2014-02-07) | 6 | +28.3% | +20.7% to +33.4% | 1 | 6 | +32.2% | 0 |
| FY14E €5.13 (2014-02-11 to 2014-07-25) | 24 | +34.5% | +21.7% to +42.9% | 16 | 24 | +29.5% | 0 |
| FY14E €4.99 (2014-08-01 to 2014-12-24) | 22 | +38.6% | +18.5% to +46.0% | 15 | 22 | +28.8% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-02-07) | 6 | +28.3% | +20.7% to +33.4% | 1 | 6 | +32.2% | 0 |
| latest print Q4 2013 (2014-02-11 to 2014-04-11) | 9 | +34.5% | +21.7% to +40.0% | 5 | 9 | +35.1% | 0 |
| latest print Q1 2014 (2014-04-15 to 2014-07-25) | 15 | +34.3% | +27.8% to +42.9% | 11 | 15 | +26.1% | 0 |
| latest print Q2 2014 (2014-08-01 to 2014-10-31) | 14 | +41.2% | +37.2% to +46.0% | 14 | 14 | +29.3% | 0 |
| latest print Q3 2014 (2014-11-04 to 2014-12-24) | 8 | +27.7% | +18.5% to +39.5% | 1 | 8 | +20.0% | 0 |

3y (52 dates with one): 24 of 52 cleared, 52 beat SPY; range +41.0% to +65.3%

1y range 10.5 54.5 excess 2y 8.2 31.5

drawdown -19.7 -19.7

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +15.0% | +3.1% to +30.5% | 0 | 4 | +5.6% | 49 |
| FY14E €4.99 (2015-01-02 to 2015-02-06) | 6 | +20.4% | +11.2% to +30.5% | 0 | 3 | +11.8% | 3 |
| FY15E €5.34 (2015-02-13 to 2015-12-30) | 47 | +15.0% | +3.1% to +28.8% | 0 | 1 | +5.2% | 46 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +20.4% | +11.2% to +30.5% | 0 | 3 | +11.8% | 3 |
| latest print Q4 2014 (2015-02-13 to 2015-04-17) | 10 | +7.7% | +4.3% to +15.0% | 0 | 0 | -2.5% | 10 |
| latest print Q1 2015 (2015-04-21 to 2015-07-24) | 14 | +13.9% | +4.7% to +21.9% | 0 | 1 | +3.0% | 13 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +17.9% | +3.1% to +28.8% | 0 | 0 | +13.1% | 13 |
| latest print Q3 2015 (2015-10-30 to 2015-12-30) | 10 | +21.6% | +13.9% to +26.1% | 0 | 0 | +13.1% | 10 |

3y (53 dates with one): 0 of 53 cleared, 8 beat SPY; range +7.2% to +46.2%

1y range -12.0 21.9 excess 2y -20.4 17.4

drawdown -19.7 -11.1

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 49 | +25.3% | +13.7% to +35.8% | 4 | 8 | +15.6% | 40 |
| class RICH, legacy tier WATCHLIST (2016-02-12 to 2016-04-08) | 3 | +22.7% | +21.7% to +27.1% | 0 | 0 | +18.4% | 3 |
| FY15E €5.34 (2016-01-08 to 2016-02-05) | 5 | +27.5% | +19.7% to +30.9% | 0 | 0 | +21.1% | 5 |
| FY16E €6.18 (2016-02-12 to 2016-12-30) | 47 | +25.0% | +13.7% to +35.8% | 4 | 8 | +15.4% | 38 |
| latest print Q3 2015 (2016-01-08 to 2016-02-05) | 5 | +27.5% | +19.7% to +30.9% | 0 | 0 | +21.1% | 5 |
| latest print Q4 2015 (2016-02-12 to 2016-04-15) | 10 | +20.4% | +14.0% to +27.1% | 0 | 0 | +17.5% | 10 |
| latest print Q1 2016 (2016-04-19 to 2016-07-22) | 14 | +28.6% | +16.6% to +35.8% | 1 | 0 | +13.3% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | +24.6% | +13.7% to +27.6% | 0 | 0 | +15.1% | 14 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +27.3% | +18.2% to +35.2% | 3 | 8 | +17.8% | 1 |

3y (52 dates with one): 31 of 52 cleared, 45 beat SPY; range +37.0% to +74.2%

1y range 0.7 21.6 excess 2y -31.9 9.3

drawdown -13.9 -11.1

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +36.9% | +19.5% to +47.9% | 40 | 51 | +18.9% | 1 |
| FY16E €6.18 (2017-01-06 to 2017-02-03) | 5 | +21.5% | +19.5% to +27.8% | 0 | 4 | +16.0% | 1 |
| FY17E €6.46 (2017-02-10 to 2017-07-21) | 24 | +35.8% | +27.5% to +45.0% | 18 | 24 | +14.8% | 0 |
| FY17E €6.41 (2017-07-28 to 2017-12-29) | 23 | +40.7% | +31.8% to +47.9% | 22 | 23 | +25.6% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +21.5% | +19.5% to +27.8% | 0 | 4 | +16.0% | 1 |
| latest print Q4 2016 (2017-02-10 to 2017-04-13) | 10 | +35.8% | +29.8% to +36.9% | 7 | 10 | +14.8% | 0 |
| latest print Q1 2017 (2017-04-19 to 2017-07-21) | 14 | +36.3% | +27.5% to +45.0% | 11 | 14 | +14.8% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | +40.2% | +31.8% to +45.7% | 13 | 14 | +25.4% | 0 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +44.1% | +39.0% to +47.9% | 9 | 9 | +26.3% | 0 |

3y (52 dates with one): 35 of 52 cleared, 52 beat SPY; range +31.5% to +76.8%

1y range -1.2 22.1 excess 2y -0.4 23.2

drawdown -13.9 -13.9

landing {'XBULL': 173, 'BULL': 36}

# OR 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "OR 2018-2021"). Same rules
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/or/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share went from €186.90 (2018-01-05) to €416.95 (2021-12-31). EPS before non-recurrent items grew from €6.41 (2016) to €7.74 (2019) and fell to €7.30 (2020), so most of the rise was the multiple: 29.2x to
57.1x the standing EPS, with a low of 25.7x in March 2018 and a high of 58.3x in November 2021. The models said RICH on all 209 dates, and every one had a positive two-year return in euros.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|---:|
| AVOID | 208 | +35.4% | +0.4% to +74.9% | 115 | 165 | 14 |
| WATCHLIST | 1 | +60.2% | +60.2% to +60.2% | 1 | 0 | 0 |
| every date (all RICH) | 209 | +35.4% | +0.4% to +74.9% | 116 | 165 | 14 |

## Observations (hypotheses)

1. **RICH held on 14 of 209 dates, its worst range so far** (23 of 86 in 2010-2013, 93 of 209 in 2014-2017). All 14 fall between May and November 2020. The call needs two misses, the 15% hurdle and SPY: in 2021, 51
   of 52 dates missed the hurdle, but all 52 beat SPY.
2. **Again only the highest multiples did clearly worse.** Two-year returns by quarter of the multiple:

   | P/E on the standing EPS | Dates | Median 2-yr return | Range | Cleared 15%/yr |
   |---|---:|---:|---|---:|
   | 25.7x to 31.1x | 52 | +45.2% | +19.4% to +63.2% | 42 |
   | 31.1x to 35.0x | 52 | +41.8% | +23.1% to +74.9% | 44 |
   | 35.0x to 39.5x | 52 | +35.4% | +10.5% to +66.7% | 30 |
   | 39.6x to 58.3x | 53 | +11.5% | +0.4% to +30.7% | 0 |

   The order is right in each quarter, which 2014-2017 showed only at the top. But the top quarter is almost all 2021 (48 of 53 dates), so it is close to one case. The class can't show any of this: it is the same
   on every date. This is the second range that points to the distance above the median, not the label, on a DURABLE company; test it on other tickers.
3. **The pandemic low was not a buy signal here.** The one date outside AVOID, 2020-03-13, returned +60.2% over two years. At 27.9x against a 25.2x median the model still called it RICH, and SPY did better.
4. **BASE on one quarter's growth swung from -18.8% to +33.5% and changed no class.** The 12 dates on -18.8% returned a median +29.1%, the 12 on +33.5% a median +7.0%. The input was most hopeful just before
   the weakest returns; the constant class hid it. On a cheaper stock such a swing could decide the class, so a pandemic-type base is worth a look elsewhere.
5. **The scenarios sat far too low, more than before.** 196 dates landed nearest XBULL and 13 nearest BULL, none nearest BASE or BEAR.
6. **A three-year window would have misled.** It turns nine dates to CHEAP or FAIR. One is 2020-03-13 (CHEAP, +60.2%). The other eight, 2021-07-30 to 2021-10-15, all stand on the +33.5% base of observation 4 and
   returned +4.2% to +13.3% over two years, none near the hurdle. The ten-year window kept that base out of the class.
7. **The choices of accounting did not matter to the class:** reported EPS, The Body Shop, IFRS 16, the zones and the dividend cut move none.
8. **Few independent cases.** Weekly dates overlap; the range is one long rerating with a break in early 2020 and its end in 2022. The excess returns carry the euro-dollar rate.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +42.4% | +19.4% to +61.4% | 40 | 51 | +30.0% | 0 |
| FY17E €6.41 (2018-01-05 to 2018-02-02) | 5 | +47.4% | +43.5% to +52.2% | 5 | 5 | +31.7% | 0 |
| FY18E €6.65 (2018-02-09 to 2018-12-28) | 47 | +40.2% | +19.4% to +61.4% | 35 | 46 | +29.5% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | +47.4% | +43.5% to +52.2% | 5 | 5 | +31.7% | 0 |
| latest print Q4 2017 (2018-02-09 to 2018-04-06) | 9 | +34.9% | +19.4% to +61.4% | 6 | 9 | +39.2% | 0 |
| latest print Q1 2018 (2018-04-13 to 2018-07-20) | 15 | +30.3% | +23.1% to +44.8% | 6 | 15 | +21.9% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | +42.4% | +34.7% to +60.4% | 14 | 14 | +26.9% | 0 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +51.9% | +43.5% to +59.9% | 9 | 8 | +31.2% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +66.0% to +118.5%

1y range 8.9 36.3 excess 2y -6.4 38.9

drawdown -24.6 -13.9

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +53.6% | +38.1% to +74.9% | 52 | 36 | +31.6% | 0 |
| FY18E €6.65 (2019-01-04 to 2019-02-01) | 5 | +52.9% | +43.6% to +59.7% | 5 | 5 | +37.3% | 0 |
| FY19E €7.08 (2019-02-08 to 2019-12-27) | 47 | +53.6% | +38.1% to +74.9% | 47 | 31 | +27.5% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +52.9% | +43.6% to +59.7% | 5 | 5 | +37.3% | 0 |
| latest print Q4 2018 (2019-02-08 to 2019-04-12) | 10 | +40.3% | +38.1% to +45.5% | 10 | 0 | +22.6% | 0 |
| latest print Q1 2019 (2019-04-17 to 2019-07-26) | 15 | +53.3% | +41.8% to +58.2% | 15 | 12 | +23.8% | 0 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +61.0% | +49.5% to +74.9% | 13 | 11 | +38.0% | 0 |
| latest print Q3 2019 (2019-10-30 to 2019-12-27) | 9 | +60.1% | +53.1% to +66.7% | 9 | 8 | +36.4% | 0 |

3y (52 dates with one): 18 of 52 cleared, 34 beat SPY; range +24.2% to +121.5%

1y range -6.9 39.7 excess 2y -6.6 19.4

drawdown -24.6 -24.6

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +29.1% | +10.2% to +64.4% | 22 | 26 | +33.9% | 14 |
| class RICH, legacy tier WATCHLIST (2020-03-13 to 2020-03-13) | 1 | +60.2% | +60.2% to +60.2% | 1 | 0 | +74.6% | 0 |
| FY19E €7.08 (2020-01-03 to 2020-01-31) | 5 | +49.2% | +38.3% to +64.4% | 5 | 4 | +38.3% | 0 |
| FY20E €7.74 (2020-02-07 to 2020-12-31) | 48 | +27.2% | +10.2% to +63.2% | 18 | 22 | +32.8% | 14 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +49.2% | +38.3% to +64.4% | 5 | 4 | +38.3% | 0 |
| latest print Q4 2019 (2020-02-07 to 2020-04-09) | 10 | +50.6% | +33.2% to +63.2% | 10 | 2 | +55.9% | 0 |
| latest print Q1 2020 (2020-04-17 to 2020-07-24) | 15 | +27.2% | +14.7% to +49.2% | 4 | 1 | +42.6% | 10 |
| latest print Q2 2020 (2020-07-31 to 2020-10-16) | 12 | +29.1% | +15.0% to +35.4% | 4 | 12 | +32.1% | 0 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +13.2% | +10.2% to +20.6% | 0 | 7 | +14.7% | 4 |

3y (53 dates with one): 23 of 53 cleared, 51 beat SPY; range +33.0% to +84.9%

1y range 9.8 51.1 excess 2y -36.0 12.7

drawdown -30.2 -21.0

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +11.7% | +0.4% to +33.5% | 1 | 52 | -0.2% | 0 |
| FY20E €7.74 (2021-01-08 to 2021-02-05) | 5 | +28.7% | +19.9% to +33.5% | 1 | 5 | +15.2% | 0 |
| FY21E €7.3 (2021-02-12 to 2021-12-31) | 47 | +11.2% | +0.4% to +30.7% | 0 | 47 | -0.9% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | +28.7% | +19.9% to +33.5% | 1 | 5 | +15.2% | 0 |
| latest print Q4 2020 (2021-02-12 to 2021-04-09) | 9 | +24.5% | +18.6% to +29.7% | 0 | 9 | +8.1% | 0 |
| latest print Q1 2021 (2021-04-16 to 2021-07-23) | 15 | +15.4% | +7.5% to +30.7% | 0 | 15 | -0.6% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-15) | 12 | +7.0% | +4.2% to +13.3% | 0 | 12 | -2.9% | 0 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | +7.5% | +0.4% to +11.5% | 0 | 11 | -3.0% | 0 |

3y (52 dates with one): 3 of 52 cleared, 18 beat SPY; range -20.2% to +58.4%

1y range -21.0 35.0 excess 2y 0.1 28.8

drawdown -30.2 -30.2

# OR 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "OR 2022-2026"). Same rules
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/or/findings_tables.py 2022,2023,2024,2025,2026`. The 155 dates to 2024-12-20 have a two-year outcome; the 52 from 2024-12-27 to
2025-12-19 have one year only, the last 52 none.

## What happened, in one paragraph

The share went from €409.55 (2022-01-07) to €451.65 (2026-12-18), with a low of €307.65 in June 2022, €450.65 at the end of 2023 and €327.20 in November 2024. EPS before non-recurrent items rose from €7.30 (2020) to
€12.71 (2025), almost all of it by 2023, so the multiple on the standing EPS fell from 56.1x to 26.9x (February 2025) before it recovered to 35.5x. The models said RICH on almost every date to early September 2024,
mostly CHEAP from then to July 2025, and changed often after that.

| Class | Dates scored | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|---:|
| RICH | 125 | -2.4% | -17.7% to +49.9% | 9 | 21 | 103 |
| FAIR | 18 | -0.3% | -5.7% to +49.4% | 1 | 0 | 1 |
| CHEAP | 12 | +37.4% | +5.3% to +42.2% | 7 | 7 | 7 |
| every date | 155 | -1.1% | -17.7% to +49.9% | 17 | 28 | 111 |

## Observations (hypotheses)

1. **RICH held on 103 of 125 dates, by far its best range** (14 of 209 in 2018-2021, 93 of 209 in 2014-2017). Until July 2022 it held on 6 of 28; from 2022-07-29 on, all 97 held. The label was RICH since 2012: what changed is
   that profit growth stopped carrying the price. EPS grew 20.9% and 27.6% in 2021 and 2022, then 7.3%, 4.8% and 0.4%.
2. **The change to CHEAP came near the low.** The first CHEAP date since 2012 is 2024-09-13 (€366.65). The five CHEAP dates to 2024-11-01 did not beat SPY (+5.3% to +30.2%); the seven from 2024-11-08 on all did (+36.5% to +42.2%). It is one
   episode.
3. **The order of the multiples breaks here.** Two-year returns by quarter of the multiple:

   | P/E on the standing EPS | Dates | Median 2-yr return | Range | Cleared 15%/yr |
   |---|---:|---:|---|---:|
   | 27.1x to 34.7x | 38 | +1.2% | -10.1% to +42.2% | 7 |
   | 34.9x to 36.9x | 39 | -5.7% | -17.1% to +49.9% | 5 |
   | 36.9x to 39.1x | 39 | -7.0% | -17.7% to +40.9% | 5 |
   | 39.2x to 56.1x | 39 | +10.0% | -15.9% to +30.2% | 0 |

   The highest multiples of early 2022 stood on €7.30 and €8.82, just before EPS reached €11.26. That speaks against the reading of 2014-2021 that distance above the median is the better signal: a multiple on last year's EPS
   overstates the price while profit jumps. The offline run that raises EPS by the first half's growth moves 53 classes; test the idea on other tickers, not here.
4. **FAIR held on 1 of 18 dates.** Ten of them are August to October 2023 (-5.7% to +7.5%). FAIR sits on a narrow band between two thresholds here and carried nothing.
5. **The scenarios sat about right for the first time:** 102 dates landed nearest BASE, 28 nearest BULL, 25 nearest XBULL, none nearest BEAR (196 of 209 nearest XBULL in 2018-2021).
6. **The classes from September 2024 are fragile.** They changed 24 times in 119 weeks, and a five-year window moves 134 of the range's 259. Most have no two-year outcome yet, so whether the changes carried information can't be said.
7. **One year on, for the 52 dates from 2024-12-27 to 2025-12-19:** CHEAP (40 dates) a median +7.4%, 10 beat SPY; FAIR (3) +3.7%, none did; RICH (9) +0.9%, none did. The order is right, the numbers are small.
8. **Few independent cases.** Weekly dates overlap; the scored part is one derating and the start of one recovery. The excess returns carry the euro-dollar rate, and SPY returned far more than its usual rate in these years.

## Tables

The script takes the upper of two middle values as the median, so an even group can differ slightly from the tables above.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 51 | +20.2% | -4.1% to +49.9% | 9 | 21 | +20.6% | 29 |
| class FAIR, legacy tier WATCHLIST (2022-06-17 to 2022-06-17) | 1 | +49.4% | +49.4% to +49.4% | 1 | 0 | +38.1% | 1 |
| FY21E €7.3 (2022-01-07 to 2022-02-04) | 5 | +20.2% | +8.7% to +24.7% | 0 | 5 | +8.8% | 0 |
| FY22E €8.82 (2022-02-10 to 2022-12-30) | 47 | +21.3% | -4.1% to +49.9% | 10 | 16 | +22.0% | 30 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | +20.2% | +8.7% to +24.7% | 0 | 5 | +8.8% | 0 |
| latest print Q4 2021 (2022-02-10 to 2022-04-14) | 10 | +25.6% | +14.7% to +35.7% | 2 | 8 | +16.2% | 2 |
| latest print Q1 2022 (2022-04-20 to 2022-07-22) | 14 | +40.8% | +19.3% to +49.9% | 8 | 8 | +29.0% | 5 |
| latest print Q2 2022 (2022-07-29 to 2022-10-14) | 12 | +15.6% | +8.1% to +25.6% | 0 | 0 | +22.7% | 12 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | +4.9% | -4.1% to +21.3% | 0 | 0 | +21.4% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -13.6% to +34.7%

1y range -11.3 38.9 excess 2y -55.9 15.4

drawdown -29.9 -17.4

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 42 | -7.5% | -17.5% to +0.9% | 0 | 0 | -10.2% | 42 |
| class FAIR, legacy tier WATCHLIST (2023-08-18 to 2023-10-27) | 10 | +1.3% | -5.7% to +7.5% | 0 | 0 | -8.2% | 0 |
| FY22E €8.82 (2023-01-06 to 2023-02-03) | 5 | -4.7% | -8.8% to -0.7% | 0 | 0 | +5.2% | 5 |
| FY23E €11.3 (2023-02-10 to 2023-12-29) | 47 | -5.7% | -17.5% to +7.5% | 0 | 0 | -10.2% | 37 |
| latest print Q3 2022 (2023-01-06 to 2023-02-03) | 5 | -4.7% | -8.8% to -0.7% | 0 | 0 | +5.2% | 5 |
| latest print Q4 2022 (2023-02-10 to 2023-04-14) | 10 | -5.5% | -13.6% to +0.9% | 0 | 0 | +2.1% | 10 |
| latest print Q1 2023 (2023-04-20 to 2023-07-21) | 14 | -7.0% | -17.5% to -2.4% | 0 | 0 | -11.4% | 14 |
| latest print Q2 2023 (2023-07-28 to 2023-10-13) | 12 | -1.7% | -8.0% to +2.8% | 0 | 0 | -9.8% | 4 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | -12.2% | -15.9% to +7.5% | 0 | 0 | -15.6% | 9 |

3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -13.7% to +15.5%

1y range -23.2 22.8 excess 2y -70.7 -38.5

drawdown -29.9 -29.9

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-06-21) | 25 | -11.8% | -17.7% to -4.1% | 0 | 0 | -15.8% | 25 |
| class FAIR, legacy tier WATCHLIST (2024-06-28 to 2024-07-26) | 5 | -2.5% | -4.2% to -1.9% | 0 | 0 | -8.7% | 0 |
| class RICH, legacy tier WATCHLIST (2024-07-31 to 2024-10-11) | 6 | +1.5% | -2.4% to +1.9% | 0 | 0 | -5.1% | 6 |
| class FAIR, legacy tier ACCUMULATE (2024-08-09 to 2024-09-06) | 2 | +4.5% | +4.0% to +4.5% | 0 | 0 | -2.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-08-16 to 2024-08-16) | 1 | +2.2% | +2.2% to +2.2% | 0 | 0 | -2.7% | 1 |
| class CHEAP, legacy tier BUY (2024-09-13 to 2024-12-20) | 10 | +38.5% | +7.5% to +42.2% | 7 | 7 | +13.0% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2024-09-20 to 2024-10-18) | 2 | +13.1% | +5.3% to +13.1% | 0 | 0 | +1.0% | 0 |
| FY23E €11.3 (2024-01-05 to 2024-02-02) | 5 | -10.1% | -13.2% to -7.4% | 0 | 0 | -16.9% | 5 |
| FY24E €12.1 (2024-02-09 to 2024-12-20) | 46 | -2.4% | -17.7% to +42.2% | 7 | 7 | -7.8% | 34 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | -10.1% | -13.2% to -7.4% | 0 | 0 | -16.9% | 5 |
| latest print Q4 2023 (2024-02-09 to 2024-04-12) | 10 | -9.9% | -17.7% to -4.1% | 0 | 0 | -14.7% | 10 |
| latest print Q1 2024 (2024-04-19 to 2024-07-26) | 15 | -11.8% | -17.0% to -1.9% | 0 | 0 | -15.2% | 10 |
| latest print Q2 2024 (2024-07-31 to 2024-10-18) | 12 | +2.2% | -2.4% to +13.1% | 0 | 0 | -2.7% | 7 |
| latest print Q3 2024 (2024-10-23 to 2024-12-20) | 9 | +38.5% | +25.8% to +42.2% | 7 | 7 | +13.0% | 7 |

3y: none yet

1y range -25.0 16.4 excess 2y -63.2 19.3

drawdown -29.9 -15.2

## OR across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py OR` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing. Returns are in euros, the index (SPY) in dollars.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 230 | 188 (82%) | 66% | +37.3% | +10.1 | 67% |
| FAIR | 25 | 6 (24%) | 58% | +2.3% | -41.3 | 4% |
| RICH | 632 | 235 (37%) | 34% | +27.9% | +2.2 | 54% |
| All | 887 | 429 (48%) |  | +28.8% | +3.3 | 56% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 59.01-95.14 | 51/0/1 | +13.8% | +14.9 | 13 | 51 of 52 |
| 2009 | 46.96-78.00 | 50/1/2 | +59.1% | +1.1 | 34 | 41 of 53 |
| 2010 | 73.10-87.33 | 38/4/10 | +20.8% | -5.1 | 3 | 25 of 52 |
| 2011 | 71.22-89.67 | 51/1/0 | +59.6% | +22.5 | 48 | 52 of 52 |
| 2012 | 80.01-105.65 | 28/1/23 | +36.7% | -6.7 | 43 | 36 of 52 |
| 2013 | 103.75-135.60 | 0/0/53 | +36.4% | +4.8 | 37 | 6 of 53 |
| 2014 | 115.40-139.10 | 0/0/52 | +34.8% | +21.8 | 32 | 0 of 52 |
| 2015 | 137.40-178.95 | 0/0/53 | +15.0% | -8.8 | 0 | 49 of 53 |
| 2016 | 145.80-175.75 | 0/0/52 | +25.1% | -10.0 | 4 | 43 of 52 |
| 2017 | 170.05-192.90 | 0/0/52 | +36.9% | +13.8 | 40 | 1 of 52 |
| 2018 | 171.10-212.30 | 0/0/52 | +41.6% | +20.6 | 40 | 0 of 52 |
| 2019 | 197.95-266.10 | 0/0/52 | +53.5% | +3.8 | 52 | 0 of 52 |
| 2020 | 216.00-314.20 | 0/0/53 | +29.1% | -0.0 | 23 | 14 of 53 |
| 2021 | 290.10-425.50 | 0/0/52 | +11.6% | +8.4 | 1 | 0 of 52 |
| 2022 | 307.65-409.55 | 0/1/51 | +20.8% | -17.5 | 10 | 30 of 52 |
| 2023 | 358.60-450.65 | 0/10/42 | -5.7% | -52.2 | 0 | 42 of 52 |
| 2024 | 327.20-455.35 | 12/7/32 | -4.1% | -41.3 | 7 | 39 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 229 | +37.3% | +8.6 | 63% |
| tier ACCUMULATE | 38 | +28.9% | -5.3 | 42% |
| tier WATCHLIST | 62 | +29.4% | -13.6 | 39% |
| tier AVOID | 558 | +27.4% | +3.2 | 56% |
| price below the EPP floor | 111 | +53.0% | +13.0 | 77% |
| price above the EPP floor | 776 | +27.6% | +1.9 | 53% |
| CHEAP on the highest EPS of the history | 190 | +43.0% | +12.4 | 72% |
| CHEAP on a lower EPS | 40 | +24.7% | -1.4 | 42% |
| label holds in every robustness variant | 622 | +32.6% | +8.1 | 70% |
| label changes in some variant | 265 | +17.5% | -11.1 | 24% |

- **CHEAP added information, RICH hardly any.** CHEAP was right on 82% of its dates against 66% for calling every date CHEAP, RICH on 37% against 34%. FAIR was right on 24% against 58%, on 25 dates only.
- **RICH was one long call.** From July 2012 to August 2024 the model said RICH on all but 18 dates. That was wrong on nearly every date of 2014, 2017, 2018, 2019 and 2021 and right on most of 2015, 2016 and 2023. The year decided, not
  the label: a growing company kept a multiple above its ten-year median for a decade.
- **Which signals ranked the returns** (Spearman over all dates): the entry price (-0.40) and the EPP gap (-0.30) best, both with the right sign in 14 of 17 years. The P/E percentile is weak over all dates (-0.13) but right in 16 of 17
  years, so it ranks dates within a year and not between years. Ratio B (-0.12) is right in 13. The adjusted gap (-0.02) says nothing and the proxy composite (-0.26) has the wrong sign, over all dates and in 10 years: good quarterly
  numbers came with high prices.
- **Below the EPP floor 85 of 111 dates beat SPY, above it 414 of 776.** 76 of the 111 are in 2008 and 2009, 31 in 2011; the price has not been below the floor since 2012.
- **The tiers do not rank beyond BUY:** BUY beat SPY on 63% of its dates, ACCUMULATE on 42%, WATCHLIST on 39%, AVOID on 56%.
- **CHEAP worked on record earnings and failed on lower ones:** right on 170 of 190 dates when the EPS in use was the highest of the history, on 18 of 40 when it was not. Those 40 run from April 2010 to January 2011, so this is one episode.
- **Labels that hold in every robustness variant were right less often than the others** (40% against 68%), because the steady RICH years were the wrong ones.
- **The kind** is DURABLE throughout.
- **Not scored yet:** the 52 dates from 2024-12-27 to 2025-12-19 have a one-year view (CHEAP +7.4%, FAIR +3.7%, RICH +0.9% at the median); the 52 of 2025-12-24 to 2026-12-18 have none. The last, 2026-12-18, is RICH, AVOID at €451.65.
- **Hypotheses, to test elsewhere and never to fold into OR's method:** (1) for a resilient consumer franchise, CHEAP on record EPS is worth acting on and RICH alone is not a reason to sell; (2) RICH starts to work when EPS growth
  falls to single digits while the multiple is still high; (3) distance above the median misleads in a year when profit jumps, because the EPS in use is last year's.
