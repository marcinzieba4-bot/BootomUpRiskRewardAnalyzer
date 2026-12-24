# SAP: findings (HINDSIGHT), 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026 and across 2008-2026

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "SAP"). These are hypotheses for the live model, to be
tested on other tickers and periods. None may feed `retro/facts/SAP.json`, `retro/build_sap.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/sap/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in dollars, so the
excess returns mix the euro-dollar rate into the comparison. `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

On the weekly dates the share went from €34.12 (2008-01-04) to a high of €39.93 (2008-09-19), a low of €23.80 (2008-11-21) and €33.00 at the end of 2009. Over two years, dividends in, the 52 dates of
2008 returned -7.2% to +63.3% and the 53 of 2009 +6.0% to +80.2%. 51 of the 105 cleared the 15%/yr hurdle (12 in 2008, 39 in 2009), 71 beat SPY and 11 lost money. The call check held on 96.

## Observations (hypotheses)

1. **The class carried no information.** CHEAP and BUY on every date covers -7% and +80% alike. The call check's 96 of 105 is the record of "always buy" in a period that ended higher, not of a skill.
2. **The entry price did the work.** The rank correlation between Ratio B and the two-year return is -0.83 in 2008 and -0.90 in 2009, but that of the price alone is -0.83 and -0.92: with the standing EPS nearly
   constant (€1.52 to €1.62), Ratio B only restates the price. All 26 dates from 2008-10-29 to 2009-04-24, bought at the crisis multiples, cleared the hurdle.
3. **The adjusted gap misled across the two years.** It was widest (+2.4) on 2008-05-09 and 2008-09-19. The second is the highest weekly close of the range, and its two-year return was -4.9%. Business Objects lifted the
   guided growth to +24-27%, and BASE carried that purchased growth forward as if it recurred. Over both years the gap's rank correlation with the return is -0.30 (-0.12 in 2008, +0.86 in 2009). Hypothesis: a guide that
   contains an acquisition should not be carried two years ahead at full rate.
4. **The October 2008 warning came with a good entry.** The first model after it (2008-10-10, €24.97) still showed July's outlook, as that release gave no new one. The share already stood at 15.6x, and the two-year return
   was +51.1%. The model had no way to know; its growth inputs were too high that day and the call held anyway.
5. **The nine dates where the call failed** are 2008-09-26 and the eight from 2009-08-07 to 2009-09-25: small gains (+6% to +21% in 2009) that lagged SPY. A three-year window would have called those of 2009 RICH, but
   it would also have called the later dates of 2009 RICH, which returned +17% to +47%.
6. **Ten-year medians after a bubble.** A 29-36x median that holds 1998-2002 made any price look cheap. The conservative case, which exits at that median, showed gains near +100% that two years did not bring:
   57 of the 105 dates landed in the BEAR band and 48 in BASE, none in BULL.

One fall and one recovery: one cycle, not evidence for a rule.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-23) | 52 | +10.7% | -7.2% to +63.3% | 12 | 50 | -0.9% | 51 |
| FY07E €1.52 (2008-01-04 to 2008-01-25) | 4 | +7.1% | -0.5% to +8.7% | 0 | 4 | -7.0% | 4 |
| FY08E €1.6 (2008-01-31 to 2008-12-23) | 48 | +12.0% | -7.2% to +63.3% | 12 | 46 | -0.3% | 47 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | +7.1% | -0.5% to +8.7% | 0 | 4 | -7.0% | 4 |
| latest print Q4 FY07 (2008-01-31 to 2008-04-25) | 13 | +10.7% | -0.2% to +15.4% | 0 | 13 | -1.6% | 13 |
| latest print Q1 FY08 (2008-05-02 to 2008-07-25) | 13 | +11.1% | +0.5% to +17.9% | 0 | 13 | -0.1% | 13 |
| latest print Q2 FY08 (2008-07-30 to 2008-10-24) | 13 | -3.3% | -7.2% to +51.1% | 3 | 12 | -8.5% | 12 |
| latest print Q3 FY08 (2008-10-29 to 2008-12-23) | 9 | +48.3% | +35.0% to +63.3% | 9 | 8 | +39.1% | 9 |

3y (52 dates with one): 12 of 52 cleared, 49 beat SPY; range -4.6% to +86.8%

1-year total returns, lowest and highest, and 2-year excess over SPY: -22.6 40.1 excess 2y -8.9 29.5

Largest fall within two years, deepest and mildest (%): -41.3 -15.6

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-30) | 53 | +45.4% | +6.0% to +80.2% | 39 | 21 | +29.3% | 45 |
| FY08E €1.6 (2009-01-02 to 2009-01-23) | 4 | +53.0% | +42.4% to +58.7% | 4 | 1 | +37.8% | 4 |
| FY09E €1.62 (2009-01-29 to 2009-12-30) | 49 | +43.6% | +6.0% to +80.2% | 35 | 20 | +28.7% | 41 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +53.0% | +42.4% to +58.7% | 4 | 1 | +37.8% | 4 |
| latest print Q4 FY08 (2009-01-29 to 2009-04-24) | 13 | +58.8% | +49.8% to +80.2% | 13 | 0 | +36.9% | 13 |
| latest print Q1 FY09 (2009-04-30 to 2009-07-24) | 13 | +49.7% | +37.3% to +55.0% | 13 | 5 | +32.3% | 13 |
| latest print Q2 FY09 (2009-07-30 to 2009-10-23) | 13 | +16.4% | +6.0% to +35.9% | 1 | 5 | +18.5% | 5 |
| latest print Q3 FY09 (2009-10-29 to 2009-12-30) | 10 | +40.7% | +27.1% to +47.3% | 8 | 10 | +28.3% | 10 |

3y (53 dates with one): 53 of 53 cleared, 52 beat SPY; range +53.6% to +114.1%

1-year total returns, lowest and highest, and 2-year excess over SPY: 2.9 38.3 excess 2y -20.2 30.6

Largest fall within two years, deepest and mildest (%): -25.4 -14.7

# 2010-2013 (HINDSIGHT)

Written after the 209 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "SAP 2010-2013"). The same rules hold as above: hypotheses only, never inputs. Tables:
`python3 retro/generators/sap/findings_tables.py 2010,2011,2012,2013`. Returns are in euros with dividends in, the special €0.35 of 2012 included; the benchmark is SPY in dollars.

## What happened, in one paragraph

The share went from €34.35 (2010-01-08) to €62.31 (2013-12-30), with a low of €31.31 (2010-02-12) and a high of €64.80 (2013-03-15) on the weekly dates. Over two years the dates of 2010 returned +25% to
+71%, those of 2011 +30% to +72%, those of 2012 -6% to +52% and those of 2013 -8% to +28%. 98 of 209 cleared the 15%/yr hurdle (45, 50, 3 and 0 by year), 102 beat SPY, 13 lost money and the call check held on 131
(50 of 52, 52 of 52, 3 of 52 and 26 of 53).

## Observations (hypotheses)

1. **The most confident calls were the worst.** All 52 dates on FY2011's €2.89 (2012-01-26 to 2013-01-18) are CHEAP and BUY, with gaps up to +1.87. None cleared the hurdle, none beat SPY and the call check held on none
   (two-year returns -8% to +31%). That EPS held €444M of released litigation provision, about €0.37 a share. On 2012-01-20 the same share, €1.46 cheaper, showed a gap of +0.60. The gain is not
   the whole story: at the derived €2.52, a sensitivity fixed before the outcomes, no date of 2012 leaves CHEAP either. The jump from one year's EPS to the next resets the multiple in a day, while the median
   still rests on the older years. Hypothesis: a call that comes from a step in the anchor, not from the price, needs a flag.
2. **The class ranked poorly.** Median two-year returns: CHEAP +39%, RICH +21%, FAIR +19%. RICH did no worse than FAIR, and beat SPY on 9 of its 16 dates. CHEAP's lead comes from 2010 and 2011 alone.
3. **The price did the work again, across years.** The rank correlation of the entry price with the two-year return is -0.84 over the range (-0.96 within 2012, but +0.05 within 2010). The adjusted gap's is +0.20, Ratio B's -0.11.
   Within one year the gap did better in 2010 (+0.54) and 2011 (+0.41) than in 2012 (+0.16) and 2013 (-0.19).
4. **2010 was right for a reason the model did not use.** Its median still held the multiples of 2000-2002. The call held on 50 of 52 dates because the share re-rated and earnings rose; a five-year window, which moves
   dates from January 2010 on toward FAIR or RICH, would have undone some of those calls.
5. **In 2013 the model was close to neutral, and so was the result.** With €2.37 as the anchor, no date was CHEAP after January 2013. The dates returned a median of about +17% in two years, less than SPY on 41 of 53.
6. **SPY sets the bar.** It returned +32% to +56% over two years for starts from January 2012 to June 2013. A European share with +16% missed the relative test, while the absolute result was not a loss.

One recovery and one plateau of one company: 209 overlapping weekly dates are about two independent two-year windows, not evidence for a rule.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-30) | 52 | +53.1% | +24.7% to +70.5% | 45 | 49 | +27.0% | 50 |
| FY09E €1.62 (2010-01-08 to 2010-01-22) | 3 | +29.1% | +26.1% to +36.3% | 1 | 3 | +22.2% | 3 |
| FY10E €1.53 (2010-01-28 to 2010-03-19) | 8 | +56.4% | +45.6% to +61.4% | 8 | 8 | +27.8% | 8 |
| FY10E €1.47 (2010-03-26 to 2010-12-30) | 41 | +53.1% | +24.7% to +70.5% | 36 | 38 | +27.3% | 39 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | +29.1% | +26.1% to +36.3% | 1 | 3 | +22.2% | 3 |
| latest print Q4 FY09 (2010-01-28 to 2010-04-23) | 13 | +52.2% | +34.6% to +61.4% | 13 | 13 | +24.4% | 13 |
| latest print Q1 FY10 (2010-04-29 to 2010-07-23) | 13 | +36.2% | +24.7% to +43.4% | 8 | 10 | +21.3% | 11 |
| latest print Q2 FY10 (2010-07-28 to 2010-10-22) | 13 | +54.3% | +44.3% to +56.9% | 13 | 13 | +29.6% | 13 |
| latest print Q3 FY10 (2010-10-28 to 2010-12-30) | 10 | +63.8% | +53.5% to +70.5% | 10 | 10 | +34.7% | 10 |

3y (52 dates with one): 50 of 52 cleared, 45 beat SPY; range +47.8% to +98.3%

1-year total returns, lowest and highest (%): -1.0 and 43.3. Two-year excess over SPY: -5.4 to 51.8

Largest fall within two years, deepest and mildest (%): -25.4 and -25.4

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-10-07) | 16 | +55.3% | +37.2% to +71.9% | 16 | 14 | +52.5% | 16 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-04 to 2011-12-30) | 27 | +42.9% | +33.4% to +57.3% | 27 | 24 | +28.4% | 27 |
| class CHEAP, legacy tier WATCHLIST (2011-04-21 to 2011-04-21) | 1 | +29.9% | +29.9% to +29.9% | 0 | 1 | +19.9% | 1 |
| class FAIR, legacy tier ACCUMULATE (2011-07-27 to 2011-12-16) | 4 | +44.6% | +30.0% to +45.9% | 3 | 0 | +34.6% | 4 |
| class FAIR, legacy tier WATCHLIST (2011-11-04 to 2011-12-09) | 4 | +39.7% | +35.7% to +40.8% | 4 | 0 | +32.6% | 4 |
| FY10E €1.47 (2011-01-07 to 2011-01-21) | 3 | +56.2% | +49.8% to +64.5% | 3 | 3 | +30.4% | 3 |
| FY11E €1.53 (2011-01-27 to 2011-03-18) | 8 | +43.6% | +36.8% to +62.3% | 8 | 8 | +23.5% | 8 |
| FY11E €1.52 (2011-03-25 to 2011-12-30) | 41 | +44.5% | +29.9% to +71.9% | 39 | 28 | +35.9% | 41 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | +56.2% | +49.8% to +64.5% | 3 | 3 | +30.4% | 3 |
| latest print Q4 FY10 (2011-01-27 to 2011-04-21) | 13 | +42.9% | +29.9% to +62.3% | 12 | 13 | +23.5% | 13 |
| latest print Q1 FY11 (2011-04-29 to 2011-07-22) | 13 | +42.1% | +33.4% to +47.4% | 13 | 13 | +34.0% | 13 |
| latest print Q2 FY11 (2011-07-27 to 2011-10-21) | 13 | +52.7% | +30.0% to +71.9% | 12 | 8 | +56.1% | 13 |
| latest print Q3 FY11 (2011-10-27 to 2011-12-30) | 10 | +44.6% | +35.7% to +57.3% | 10 | 2 | +34.6% | 10 |

3y (52 dates with one): 12 of 52 cleared, 3 beat SPY; range +24.5% to +79.5%

1-year total returns, lowest and highest (%): 7.8 and 60.2. Two-year excess over SPY: -10.7 to 45.3

Largest fall within two years, deepest and mildest (%): -25.4 and -19.0

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2012-01-06 to 2012-01-13) | 2 | +51.6% | +47.1% to +51.6% | 2 | 2 | +38.9% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-20 to 2012-01-20) | 1 | +42.3% | +42.3% to +42.3% | 1 | 0 | +33.3% | 1 |
| class CHEAP, legacy tier BUY (2012-01-26 to 2012-12-28) | 49 | +15.8% | -5.8% to +30.8% | 0 | 0 | +11.2% | 0 |
| FY11E €1.52 (2012-01-06 to 2012-01-20) | 3 | +47.1% | +42.3% to +51.6% | 3 | 2 | +36.5% | 3 |
| FY12E €2.89 (2012-01-26 to 2012-12-28) | 49 | +15.8% | -5.8% to +30.8% | 0 | 0 | +11.2% | 0 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +47.1% | +42.3% to +51.6% | 3 | 2 | +36.5% | 3 |
| latest print Q4 FY11 (2012-01-26 to 2012-04-20) | 13 | +19.6% | +3.2% to +29.2% | 0 | 0 | +15.7% | 0 |
| latest print Q1 FY12 (2012-04-26 to 2012-07-20) | 13 | +24.1% | +15.4% to +30.8% | 0 | 0 | +22.9% | 0 |
| latest print Q2 FY12 (2012-07-25 to 2012-10-19) | 13 | +12.4% | +2.7% to +22.4% | 0 | 0 | +7.1% | 0 |
| latest print Q3 FY12 (2012-10-25 to 2012-12-28) | 10 | -1.8% | -5.8% to -0.4% | 0 | 0 | -3.8% | 0 |

3y (52 dates with one): 3 of 52 cleared, 0 beat SPY; range +8.4% to +57.9%

1-year total returns, lowest and highest (%): -2.1 and 48.3. Two-year excess over SPY: -55.4 to 3.7

Largest fall within two years, deepest and mildest (%): -21.5 and -19.4

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-18) | 3 | -2.2% | -8.1% to +2.4% | 0 | 0 | -7.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-01-24 to 2013-11-01) | 32 | +16.6% | -2.0% to +27.9% | 0 | 3 | +7.2% | 18 |
| class RICH, legacy tier AVOID (2013-03-08 to 2013-12-30) | 11 | +21.0% | +2.4% to +27.7% | 0 | 7 | +4.4% | 4 |
| class RICH, legacy tier WATCHLIST (2013-03-22 to 2013-12-13) | 5 | +12.9% | +9.1% to +27.5% | 0 | 2 | -5.2% | 3 |
| class FAIR, legacy tier ACCUMULATE (2013-06-21 to 2013-07-05) | 2 | +19.9% | +18.5% to +19.9% | 0 | 0 | +10.8% | 1 |
| FY12E €2.89 (2013-01-04 to 2013-01-18) | 3 | -2.2% | -8.1% to +2.4% | 0 | 0 | -7.2% | 0 |
| FY13E €2.37 (2013-01-24 to 2013-12-30) | 50 | +17.9% | -2.0% to +27.9% | 0 | 12 | +5.2% | 26 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-18) | 3 | -2.2% | -8.1% to +2.4% | 0 | 0 | -7.2% | 0 |
| latest print Q4 FY12 (2013-01-24 to 2013-04-12) | 12 | +5.4% | -2.0% to +19.6% | 0 | 0 | -4.8% | 4 |
| latest print Q1 FY13 (2013-04-19 to 2013-07-12) | 13 | +18.3% | +10.2% to +21.2% | 0 | 0 | +2.6% | 8 |
| latest print Q2 FY13 (2013-07-19 to 2013-10-18) | 14 | +14.4% | +7.6% to +27.5% | 0 | 1 | +10.5% | 12 |
| latest print Q3 FY13 (2013-10-22 to 2013-12-30) | 11 | +23.4% | +21.0% to +27.9% | 0 | 11 | +5.3% | 2 |

3y (53 dates with one): 5 of 53 cleared, 24 beat SPY; range +13.3% to +56.6%

1-year total returns, lowest and highest (%): -14.9 and 13.3. Two-year excess over SPY: -51.8 to 7.6

Largest fall within two years, deepest and mildest (%): -21.5 and -18.6

# 2014-2017 (HINDSIGHT)

Written after the 208 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "SAP 2014-2017"). The same rules hold as above: hypotheses only, never inputs. Tables:
`python3 retro/generators/sap/findings_tables.py 2014,2015,2016,2017`. Returns are in euros with dividends in; the benchmark is SPY in dollars.

## What happened, in one paragraph

The share went from €61.00 (2014-01-10) to €93.45 (2017-12-29), with a low of €51.87 (2014-10-21) and a high of €98.85 (2017-11-03) on the weekly dates. No date lost money over two years: those of 2014 returned
+16% to +62%, those of 2015 +31% to +67%, those of 2016 +8% to +57% and those of 2017 +7% to +39%. 106 of 208 cleared the 15%/yr hurdle (27, 52, 22 and 5 by year), 143 beat SPY (51, 51, 14 and 27) and the
call check held on 84 (28 of 51, 2 of 53, 29 of 52 and 25 of 52).

## Observations (hypotheses)

1. **RICH came far too early.** The 34 RICH dates before 2015-10-16 returned a median of +41%, all beat SPY and the call held on none. AVOID at €62.84 on 2015-02-27 was followed by €98.85 on 2017-11-03.
   The multiple measured against a standing EPS that did not grow (€2.78, 2.74, 2.56) while the price followed something else: SAP's non-IFRS EPS rose every year (€3.35 to €3.89). The sensitivity fixed before the
   outcomes already showed that this basis moves 99 classes, all cheaper. Hypothesis: where reported EPS is held down by purchase accounting, share-based pay and restructuring, a RICH call on it needs a second look.
   This is one company and one bull market; it is no reason to change the EPS rule here.
2. **One class for 116 weeks.** From 2015-10-16 every date is RICH and AVOID; the two-year returns run from +7% to +57%, 51 beat SPY and 38 cleared the hurdle. As in 2008-2009, when every date was CHEAP, a class that
   never changes carries no timing.
3. **CHEAP was right and rare.** All 16 CHEAP dates (€52 to €57, 15 of them in 2014) beat SPY and the call held on all; the median return was +34%. But the 42 FAIR dates did better (median +45%, all 42 beat SPY), so the order of
   the classes says little.
4. **The adjusted gap ranked better than the class.** Its rank correlation with the two-year return is +0.51 over the range and +0.91 within 2015, against -0.54 and -0.89 for the price alone. Within a year the gap
   mostly restates the price, as before; within 2016 and 2017, once ratio B is infinite, it ranks hardly at all (+0.17 and +0.08).
5. **The best entries followed bad news.** The highest two-year returns start between 2015-09-04 and 2015-10-09 (€57 to €60, down from €66 in early August) and in October 2014 (€52 to €55, after SAP cut its profit outlook).
   The model called them FAIR or CHEAP: right in direction, modest in tone.
6. **Late RICH was half right.** The call held on 55 of the 116 dates from 2015-10-16, most of them from January to April 2016 and from October 2016 to April 2017. It held because the share lagged the hurdle and
   SPY, not because it fell: no date lost money.

One long re-rating of one company: 208 overlapping weekly dates are about two independent two-year windows, not evidence for a rule.

## Tables

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-01-10) | 1 | +19.9% | +19.9% to +19.9% | 0 | 1 | +7.2% | 0 |
| class RICH, legacy tier WATCHLIST (2014-01-17 to 2014-09-12) | 6 | +34.7% | +19.9% to +38.3% | 4 | 6 | +17.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-01-22 to 2014-12-23) | 27 | +27.7% | +15.7% to +48.5% | 12 | 27 | +19.8% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-31 to 2014-11-14) | 13 | +32.9% | +25.0% to +52.9% | 7 | 13 | +23.1% | 13 |
| class CHEAP, legacy tier BUY (2014-03-14 to 2014-10-21) | 2 | +62.4% | +34.7% to +62.4% | 2 | 2 | +40.4% | 2 |
| class RICH, legacy tier ACCUMULATE (2014-08-22 to 2014-09-19) | 2 | +41.1% | +36.2% to +41.1% | 2 | 2 | +23.3% | 0 |
| FY13E €2.37 (2014-01-10 to 2014-01-17) | 2 | +19.9% | +19.9% to +19.9% | 0 | 2 | +8.2% | 0 |
| FY14E €2.79 (2014-01-22 to 2014-03-14) | 8 | +25.7% | +15.7% to +34.7% | 2 | 8 | +17.0% | 7 |
| FY14E €2.78 (2014-03-21 to 2014-12-23) | 41 | +35.3% | +19.8% to +62.4% | 25 | 41 | +20.9% | 21 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-17) | 2 | +19.9% | +19.9% to +19.9% | 0 | 2 | +8.2% | 0 |
| latest print Q4 FY13 (2014-01-22 to 2014-04-11) | 12 | +25.0% | +15.7% to +34.7% | 2 | 12 | +17.0% | 11 |
| latest print Q1 FY14 (2014-04-17 to 2014-07-11) | 13 | +27.7% | +19.8% to +33.9% | 2 | 13 | +20.5% | 11 |
| latest print Q2 FY14 (2014-07-18 to 2014-10-17) | 14 | +40.1% | +22.9% to +52.3% | 13 | 14 | +20.9% | 2 |
| latest print Q3 FY14 (2014-10-21 to 2014-12-23) | 10 | +46.1% | +39.7% to +62.4% | 10 | 10 | +32.5% | 4 |

3y (51 dates with one): 48 of 51 cleared, 51 beat SPY; range +42.9% to +90.3%

1-year total returns, lowest and highest (%): -9.0 and 38.6. Two-year excess over SPY: 5.1 to 47.7

Largest fall within two years, deepest and mildest (%): -21.0 and -21.0

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2015-01-02 to 2015-01-21) | 3 | +49.3% | +47.3% to +55.9% | 3 | 3 | +29.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2015-01-09 to 2015-01-09) | 1 | +58.8% | +58.8% to +58.8% | 1 | 1 | +36.5% | 1 |
| class FAIR, legacy tier WATCHLIST (2015-01-30 to 2015-10-09) | 12 | +55.1% | +46.6% to +67.2% | 12 | 12 | +45.5% | 0 |
| class RICH, legacy tier AVOID (2015-02-27 to 2015-12-30) | 37 | +40.5% | +30.6% to +52.9% | 36 | 35 | +23.6% | 1 |
| FY14E €2.78 (2015-01-02 to 2015-01-16) | 3 | +49.3% | +47.3% to +58.8% | 3 | 3 | +29.7% | 1 |
| FY15E €2.74 (2015-01-21 to 2015-12-30) | 50 | +43.7% | +30.6% to +67.2% | 49 | 48 | +26.3% | 1 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-16) | 3 | +49.3% | +47.3% to +58.8% | 3 | 3 | +29.7% | 1 |
| latest print Q4 FY14 (2015-01-21 to 2015-04-17) | 13 | +43.2% | +36.1% to +55.9% | 13 | 13 | +21.2% | 0 |
| latest print Q1 FY15 (2015-04-22 to 2015-07-17) | 13 | +44.8% | +34.8% to +52.9% | 13 | 13 | +24.1% | 0 |
| latest print Q2 FY15 (2015-07-22 to 2015-10-16) | 13 | +51.9% | +36.6% to +67.2% | 13 | 13 | +44.1% | 0 |
| latest print Q3 FY15 (2015-10-21 to 2015-12-30) | 11 | +34.8% | +30.6% to +44.5% | 10 | 9 | +24.9% | 1 |

3y (53 dates with one): 25 of 53 cleared, 39 beat SPY; range +22.7% to +93.3%

1-year total returns, lowest and highest (%): -0.6 and 44.4. Two-year excess over SPY: -3.5 to 43.6

Largest fall within two years, deepest and mildest (%): -21.0 and -12.6

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +30.9% | +8.2% to +57.0% | 22 | 14 | +28.1% | 29 |
| FY15E €2.74 (2016-01-08 to 2016-01-15) | 2 | +38.9% | +30.8% to +38.9% | 1 | 0 | +30.3% | 1 |
| FY16E €2.56 (2016-01-22 to 2016-12-30) | 50 | +30.9% | +8.2% to +57.0% | 21 | 14 | +26.2% | 28 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-15) | 2 | +38.9% | +30.8% to +38.9% | 1 | 0 | +30.3% | 1 |
| latest print Q4 FY15 (2016-01-22 to 2016-04-15) | 13 | +29.1% | +21.4% to +32.2% | 1 | 0 | +31.6% | 11 |
| latest print Q1 FY16 (2016-04-21 to 2016-07-15) | 13 | +45.2% | +25.0% to +57.0% | 12 | 12 | +33.2% | 1 |
| latest print Q2 FY16 (2016-07-21 to 2016-10-14) | 13 | +33.4% | +27.6% to +37.3% | 8 | 2 | +19.9% | 5 |
| latest print Q3 FY16 (2016-10-21 to 2016-12-30) | 11 | +18.6% | +8.2% to +28.0% | 0 | 0 | +18.4% | 11 |

3y (52 dates with one): 23 of 52 cleared, 33 beat SPY; range +27.9% to +87.6%

1-year total returns, lowest and highest (%): 11.8 and 44.8. Two-year excess over SPY: -23.1 to 18.2

Largest fall within two years, deepest and mildest (%): -20.4 and -11.3

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +23.3% | +6.5% to +39.1% | 5 | 27 | +9.0% | 25 |
| FY16E €2.56 (2017-01-06 to 2017-01-20) | 3 | +8.9% | +6.5% to +14.3% | 0 | 0 | +12.6% | 3 |
| FY17E €3.03 (2017-01-25 to 2017-02-24) | 5 | +11.5% | +9.3% to +12.6% | 0 | 0 | +9.5% | 5 |
| FY17E €3.04 (2017-03-03 to 2017-12-29) | 44 | +23.9% | +9.3% to +39.1% | 5 | 27 | +8.6% | 17 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-20) | 3 | +8.9% | +6.5% to +14.3% | 0 | 0 | +12.6% | 3 |
| latest print Q4 FY16 (2017-01-25 to 2017-04-21) | 13 | +11.6% | +9.3% to +14.9% | 0 | 0 | +6.5% | 13 |
| latest print Q1 FY17 (2017-04-26 to 2017-07-14) | 12 | +24.9% | +17.9% to +39.1% | 3 | 8 | +4.2% | 4 |
| latest print Q2 FY17 (2017-07-21 to 2017-10-13) | 13 | +23.5% | +14.3% to +29.6% | 0 | 8 | +12.2% | 5 |
| latest print Q3 FY17 (2017-10-20 to 2017-12-29) | 11 | +30.5% | +23.9% to +35.6% | 2 | 11 | +8.9% | 0 |

3y (52 dates with one): 10 of 52 cleared, 22 beat SPY; range -0.4% to +64.6%

1-year total returns, lowest and highest (%): -7.1 and 19.3. Two-year excess over SPY: -17.1 to 12.8

Largest fall within two years, deepest and mildest (%): -21.8 and -21.8

# 2018-2021 (HINDSIGHT)

Written after the 209 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "SAP 2018-2021"). The same rules hold as above: hypotheses only, never inputs. Tables:
`python3 retro/generators/sap/findings_tables.py 2018,2019,2020,2021`. Returns are in euros with dividends in; the benchmark is SPY in dollars.

## What happened, in one paragraph

The share went from €96.44 (2018-01-05) to €124.90 (2021-12-30), with a low of €82.47 (2018-03-02) and a high of €139.76 (2020-08-28) on the weekly dates. Over two years, dividends in, the dates of 2018
returned -1% to +54%, those of 2019 -3% to +25%, those of 2020 -36% to +17% and those of 2021 0% to +32%. 23 of 209 cleared the 15%/yr hurdle (22 in 2018, 1 in 2021), 82 beat SPY (41 in 2018, 41 in 2021), 43 lost
money and the call check held on 127 (11, 52, 53 and 11 by year).

## Observations (hypotheses)

1. **RICH on every date was right for two years and wrong for two.** It held on all 105 dates of 2019 and 2020 and on 22 of the 104 of 2018 and 2021. A constant call cannot tell these apart; the record is that of "never buy" in a period when
   SPY did far better than SAP.
2. **The entry price ranked the returns, as in every range so far.** The rank correlation of the price with the two-year return is -0.70 over the range and -0.89 within 2020; that of the adjusted gap is +0.55, but only +0.21 and
   +0.29 within 2020 and 2019, and -0.42 within 2018.
3. **The deepest gaps came before the losses.** The 51 dates with an adjusted gap of -2 or lower, 40 of them in 2020, returned -36% to +12%, median -7%. Part of that depth was an artefact: FY2019's restructuring lowers the
   anchor to €2.78, and the sensitivity fixed before the outcomes shows the class does not need it.
4. **The outlook cut of October 2020 gave the better entry.** The share fell from €124.90 to €91.49 within a week. Bought before it (2020-10-23), it lost 23% over two years; after it, it made 12%. The model could
   not see it coming, and it read both dates alike.
5. **In 2021 the guided growth, not the multiple, made the class.** With the multiple at its median, BASE took an outlook of 0% to +2% that SAP explained by customers moving to subscriptions. Two-year returns stayed modest (median +8%),
   but over three years 47 of 52 dates cleared the hurdle and all beat SPY (+37% to +110%). Hypothesis: when a company moves from licences to subscriptions, a low revenue outlook understates what follows, and a two-year window
   may be too short to show it.
6. **Equity gains lifted the 2021 anchor.** €4.35 holds gains on venture investments. Without them (€3.51) no class changes, so nothing here tests whether the higher anchor misled.

One plateau, one fall and one recovery of one company: 209 overlapping weekly dates are about two independent two-year windows, not evidence for a rule.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +28.3% | -1.2% to +54.2% | 22 | 41 | +21.1% | 11 |
| FY17E €3.04 (2018-01-05 to 2018-01-26) | 4 | +39.6% | +27.9% to +41.5% | 3 | 4 | +20.9% | 0 |
| FY18E €3.35 (2018-01-31 to 2018-12-28) | 48 | +26.9% | -1.2% to +54.2% | 19 | 37 | +23.8% | 11 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | +39.6% | +27.9% to +41.5% | 3 | 4 | +20.9% | 0 |
| latest print Q4 FY17 (2018-01-31 to 2018-04-20) | 12 | +33.3% | +6.1% to +54.2% | 6 | 12 | +33.9% | 0 |
| latest print Q1 FY18 (2018-04-25 to 2018-07-13) | 12 | +22.8% | +12.4% to +36.8% | 2 | 11 | +16.4% | 1 |
| latest print Q2 FY18 (2018-07-20 to 2018-10-12) | 13 | +37.8% | +28.8% to +42.3% | 10 | 13 | +14.9% | 0 |
| latest print Q3 FY18 (2018-10-19 to 2018-12-28) | 11 | +14.5% | -1.2% to +40.7% | 1 | 1 | +31.3% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +13.6% to +49.3%

1-year total returns, lowest and highest (%): -8.9 and 41.7. Two-year excess over SPY: -36.6 to 27.4

Largest fall within two years, deepest and mildest (%): -36.6 and -21.8

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +8.5% | -2.6% to +25.4% | 0 | 0 | +5.2% | 52 |
| FY18E €3.35 (2019-01-04 to 2019-01-25) | 4 | +22.6% | +14.2% to +25.4% | 0 | 0 | +32.0% | 4 |
| FY19E €3.42 (2019-01-30 to 2019-12-27) | 48 | +7.7% | -2.6% to +22.3% | 0 | 0 | +3.4% | 48 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +22.6% | +14.2% to +25.4% | 0 | 0 | +32.0% | 4 |
| latest print Q4 FY18 (2019-01-30 to 2019-04-18) | 12 | +12.7% | +4.3% to +22.2% | 0 | 0 | +20.3% | 12 |
| latest print Q1 FY19 (2019-04-25 to 2019-07-12) | 12 | +5.3% | -0.4% to +8.6% | 0 | 0 | +2.2% | 12 |
| latest print Q2 FY19 (2019-07-19 to 2019-10-18) | 14 | +15.8% | +4.2% to +22.3% | 0 | 0 | +5.2% | 14 |
| latest print Q3 FY19 (2019-10-22 to 2019-12-27) | 10 | +4.4% | -2.6% to +8.5% | 0 | 0 | -5.9% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.7% to +49.6%

1-year total returns, lowest and highest (%): -22.2 and 41.1. Two-year excess over SPY: -54.1 to -21.1

Largest fall within two years, deepest and mildest (%): -36.6 and -36.6

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-30) | 53 | -9.5% | -35.9% to +17.4% | 0 | 0 | -5.8% | 53 |
| FY19E €3.42 (2020-01-03 to 2020-01-24) | 4 | +0.3% | -5.9% to +6.0% | 0 | 0 | -5.5% | 4 |
| FY20E €2.8 (2020-01-29 to 2020-02-21) | 4 | -7.6% | -17.2% to -7.0% | 0 | 0 | -5.1% | 4 |
| FY20E €2.78 (2020-02-28 to 2020-12-30) | 45 | -11.8% | -35.9% to +17.4% | 0 | 0 | -5.8% | 45 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-24) | 4 | +0.3% | -5.9% to +6.0% | 0 | 0 | -5.5% | 4 |
| latest print Q4 FY19 (2020-01-29 to 2020-04-17) | 12 | -6.1% | -17.2% to +17.4% | 0 | 0 | +6.5% | 12 |
| latest print Q1 FY20 (2020-04-22 to 2020-07-24) | 14 | -19.1% | -32.6% to -5.1% | 0 | 0 | -1.5% | 14 |
| latest print Q2 FY20 (2020-07-28 to 2020-10-23) | 13 | -31.6% | -35.9% to -23.4% | 0 | 0 | -21.0% | 13 |
| latest print Q3 FY20 (2020-10-30 to 2020-12-30) | 10 | +7.8% | -6.1% to +11.5% | 0 | 0 | -1.6% | 10 |

3y (53 dates with one): 1 of 53 cleared, 10 beat SPY; range -13.3% to +54.1%

1-year total returns, lowest and highest (%): -16.6 and 39.0. Two-year excess over SPY: -81.9 to -3.7

Largest fall within two years, deepest and mildest (%): -40.3 and -36.6

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-30) | 47 | +7.9% | +0.3% to +32.4% | 1 | 36 | -10.9% | 11 |
| class RICH, legacy tier WATCHLIST (2021-02-26 to 2021-03-26) | 5 | +11.7% | +9.0% to +15.0% | 0 | 5 | -5.9% | 0 |
| FY20E €2.78 (2021-01-08 to 2021-01-22) | 3 | +6.3% | +0.4% to +8.1% | 0 | 0 | -8.4% | 3 |
| FY21E €4.35 (2021-01-29 to 2021-12-30) | 49 | +8.4% | +0.3% to +32.4% | 1 | 41 | -9.9% | 8 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-22) | 3 | +6.3% | +0.4% to +8.1% | 0 | 0 | -8.4% | 3 |
| latest print Q4 FY20 (2021-01-29 to 2021-04-16) | 12 | +9.0% | +3.5% to +15.0% | 0 | 9 | -8.6% | 3 |
| latest print Q1 FY21 (2021-04-23 to 2021-07-16) | 13 | +8.7% | +1.0% to +12.3% | 0 | 11 | -13.2% | 2 |
| latest print Q2 FY21 (2021-07-22 to 2021-10-15) | 13 | +5.7% | +0.3% to +10.4% | 0 | 10 | -10.9% | 3 |
| latest print Q3 FY21 (2021-10-22 to 2021-12-30) | 11 | +15.3% | +3.4% to +32.4% | 1 | 11 | -2.0% | 0 |

3y (52 dates with one): 47 of 52 cleared, 52 beat SPY; range +36.7% to +109.9%

1-year total returns, lowest and highest (%): -31.1 and 18.2. Two-year excess over SPY: -8.8 to 28.4

Largest fall within two years, deepest and mildest (%): -37.2 and -35.1

# 2022-2026 (HINDSIGHT)

Written after the 259 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "SAP 2022-2026"). The same rules hold as above: hypotheses only, never inputs. Tables:
`python3 retro/generators/sap/findings_tables.py 2022,2023,2024,2025,2026`. Returns are in euros with dividends in; the benchmark is SPY in dollars. Prices run to 2026-12-23, so 155 dates (to 2024-12-20) have a
two-year result and 104 do not yet.

## What happened, in one paragraph

The share went from €121.28 (2022-01-07) down to €81.06 (2022-09-23), up to €276.95 (2025-02-14) and back to €187.20 (2026-12-18), with €134.14 on 2026-06-19 on the way. Over two years, dividends in, the dates of 2022 returned +17% to
+160%, those of 2023 +45% to +160% and those of 2024 -32% to +54%. 104 of 155 cleared the 15%/yr hurdle (49, 52 and 3 by year), 104 beat SPY (52, 50 and 2), 39 lost money (all in 2024), and the call check held on 79 (31, 0 and 48).

## Observations (hypotheses)

1. **CHEAP was right on all 31 dates of 2022 (+75% to +160%), but for a poor reason.** It rests on €4.46 of EPS that holds €2.4 billion of net gains on venture holdings. Without them every one of those dates reads RICH, as fixed
   before the outcomes. The low price did the work: FAIR and RICH dates of the same months returned +112% to +146% and, from 2022-01-28, +52% to +143%.
2. **RICH was wrong on all 51 dates of 2023, the costliest miss of the series.** The anchor fell from €4.46 to €1.95 on 2023-01-26 because the same holdings lost money. The multiple doubled within a week while the price fell 2%, and the share
   then returned +45% to +160%. Hypothesis: where results on equity holdings drive reported EPS both ways, an anchor on reported EPS reads their swing as a change of price. SAP itself took them out of its non-IFRS figures from 2024.
3. **RICH was right on 48 of the 51 dates of 2024,** at €137 to €242, and on the one-year view of 2025: all 53 dates since 2024-12-27 with a full year trail SPY, with a median of -30%. The verdict had not changed since January 2023,
   so the timing was not the model's: it had said the same at €105.
4. **The entry price ranked the returns again:** a rank correlation of -0.81 with the two-year return over the range (-0.63, -0.89 and -0.39 by year). The adjusted gap reaches +0.59 (+0.76, +0.21 and +0.50).
5. **The sequence of 2026 looks better, on half a year of prices.** After the anchor returned to €6.24 the class moved again. The 14 CHEAP dates with a six-month mark stand at +18% to +48% and all beat SPY; the 7 FAIR ones at -7% to
   +13%, none ahead. That is one rebound, not a result.
6. **Guided growth was no warning.** The outlook rose from +4-6% to +12-13% while the share first more than tripled and then more than halved (€128.32 at the lowest close, 2026-07-23). The dates of 2024, with the faster guide, did worst.

One fall, one tripling and one halving of one company: 155 overlapping weekly dates are about one and a half independent two-year windows, not evidence for a rule.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-21) | 3 | +24.0% | +16.7% to +26.6% | 0 | 3 | +2.8% | 0 |
| class RICH, legacy tier WATCHLIST (2022-01-28 to 2022-12-02) | 4 | +60.8% | +52.1% to +121.0% | 4 | 4 | +18.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-02-18 to 2022-04-14) | 9 | +80.7% | +65.8% to +85.7% | 9 | 9 | +34.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-04-22 to 2022-12-30) | 6 | +129.5% | +74.8% to +149.6% | 6 | 6 | +82.3% | 6 |
| class CHEAP, legacy tier BUY (2022-05-06 to 2022-10-21) | 25 | +117.4% | +84.3% to +160.4% | 25 | 25 | +70.4% | 25 |
| class FAIR, legacy tier WATCHLIST (2022-11-11 to 2022-11-25) | 3 | +113.1% | +111.9% to +114.8% | 3 | 3 | +70.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-12-09 to 2022-12-16) | 2 | +146.3% | +139.2% to +146.3% | 2 | 2 | +86.7% | 0 |
| FY21E €4.35 (2022-01-07 to 2022-01-21) | 3 | +24.0% | +16.7% to +26.6% | 0 | 3 | +2.8% | 0 |
| FY22E €4.46 (2022-01-28 to 2022-12-30) | 49 | +108.1% | +52.1% to +160.4% | 49 | 49 | +68.3% | 31 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-21) | 3 | +24.0% | +16.7% to +26.6% | 0 | 3 | +2.8% | 0 |
| latest print Q4 FY21 (2022-01-28 to 2022-04-14) | 12 | +78.8% | +52.1% to +85.7% | 12 | 12 | +33.2% | 0 |
| latest print Q1 FY22 (2022-04-22 to 2022-07-15) | 13 | +99.0% | +74.8% to +120.1% | 13 | 13 | +55.5% | 13 |
| latest print Q2 FY22 (2022-07-22 to 2022-10-21) | 14 | +135.2% | +101.1% to +160.4% | 14 | 14 | +88.0% | 14 |
| latest print Q3 FY22 (2022-10-26 to 2022-12-30) | 10 | +129.5% | +111.9% to +149.6% | 10 | 10 | +79.6% | 4 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +99.4% to +205.9%

1-year total returns, lowest and highest (%): -13.6 and 56.8. Two-year excess over SPY: 13.4 to 101.9

Largest fall within two years, deepest and mildest (%): -34.1 and -9.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2023-01-06 to 2023-01-06) | 1 | +137.9% | +137.9% to +137.9% | 1 | 1 | +85.6% | 0 |
| class RICH, legacy tier WATCHLIST (2023-01-13 to 2023-01-20) | 2 | +143.3% | +130.5% to +143.3% | 2 | 2 | +81.4% | 0 |
| class RICH, legacy tier AVOID (2023-01-27 to 2023-12-29) | 49 | +102.8% | +44.9% to +160.5% | 49 | 47 | +84.9% | 0 |
| FY22E €4.46 (2023-01-06 to 2023-01-20) | 3 | +137.9% | +130.5% to +143.3% | 3 | 3 | +81.4% | 0 |
| FY23E €1.95 (2023-01-27 to 2023-02-24) | 5 | +153.5% | +138.2% to +160.5% | 5 | 5 | +85.0% | 0 |
| FY23E €1.94 (2023-03-03 to 2023-04-14) | 7 | +123.1% | +101.0% to +152.1% | 7 | 7 | +85.1% | 0 |
| FY23E €2.8 (2023-04-21 to 2023-12-29) | 37 | +92.0% | +44.9% to +122.3% | 37 | 35 | +84.3% | 0 |
| latest print Q3 FY22 (2023-01-06 to 2023-01-20) | 3 | +137.9% | +130.5% to +143.3% | 3 | 3 | +81.4% | 0 |
| latest print Q4 FY22 (2023-01-27 to 2023-04-14) | 12 | +138.2% | +101.0% to +160.5% | 12 | 12 | +85.1% | 0 |
| latest print Q1 FY23 (2023-04-21 to 2023-07-14) | 13 | +116.2% | +89.3% to +122.3% | 13 | 13 | +81.3% | 0 |
| latest print Q2 FY23 (2023-07-21 to 2023-10-13) | 13 | +91.1% | +72.3% to +121.3% | 13 | 13 | +93.4% | 0 |
| latest print Q3 FY23 (2023-10-19 to 2023-12-29) | 11 | +54.2% | +44.9% to +92.0% | 11 | 9 | +76.1% | 0 |

3y (51 dates with one): 21 of 52 cleared, 4 beat SPY; range +11.7% to +104.4%

1-year total returns, lowest and highest (%): 35.2 and 78.6. Two-year excess over SPY: -6.8 to 106.7

Largest fall within two years, deepest and mildest (%): -26.9 and -9.2

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | -6.2% | -32.3% to +53.7% | 3 | 2 | +4.7% | 48 |
| FY23E €2.8 (2024-01-05 to 2024-01-19) | 3 | +50.2% | +34.7% to +53.7% | 3 | 2 | +67.1% | 0 |
| FY24E €3.05 (2024-01-24 to 2024-02-23) | 5 | +6.6% | +1.5% to +25.9% | 0 | 0 | +41.8% | 5 |
| FY24E €3.08 (2024-03-01 to 2024-12-20) | 43 | -10.9% | -32.3% to +2.3% | 0 | 0 | -0.2% | 43 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-19) | 3 | +50.2% | +34.7% to +53.7% | 3 | 2 | +67.1% | 0 |
| latest print Q4 FY23 (2024-01-24 to 2024-04-19) | 13 | +0.2% | -18.5% to +25.9% | 0 | 0 | +32.0% | 13 |
| latest print Q1 FY24 (2024-04-23 to 2024-07-19) | 13 | -16.9% | -26.1% to -3.5% | 0 | 0 | +15.5% | 13 |
| latest print Q2 FY24 (2024-07-23 to 2024-10-18) | 13 | -5.9% | -32.3% to -0.1% | 0 | 0 | -8.4% | 13 |
| latest print Q3 FY24 (2024-10-22 to 2024-12-20) | 9 | -10.9% | -22.0% to +2.3% | 0 | 0 | -22.8% | 9 |

3y: none yet

1-year total returns, lowest and highest (%): -12.7 and 74.0. Two-year excess over SPY: -68.3 to 3.7

Largest fall within two years, deepest and mildest (%): -54.2 and -28.0

2025 and 2026: no date has a two-year result yet. One-year view of 2025 (52 dates): -47.4% to +2.3%, 51 of them negative.

# Across 2008-2026 (HINDSIGHT)

Written once the last range was scored: 990 weekly dates, 886 of them (to 2024-12-20) with a two-year result. The tables are printed by `python3 retro/tools/all_years_summary.py SAP --tables`, and `--check` proves they still match the
archive. Hypotheses for the live model, never inputs.

1. **The label beat its own base rate, by a modest margin.** CHEAP was right on 238 of 301 dates (79%, against 62% for the same call on every date), RICH on 237 of 493 (48% against 37%), FAIR on 42 of 92 (46% against 41%). In total 517 of
   886 (58%). Median two-year return: +40% after CHEAP, +28% after FAIR, +20% after RICH.
2. **Calling SAP RICH was wrong more often than right.** RICH dates still returned a median of +20%, about the index. The class was RICH on every date of 2016 to 2021 and of 2024, and on all but one of 2023: a quality premium that lasted
   far longer than the ten-year window expected.
3. **Long constant runs carry no timing.** CHEAP on the first 186 dates (to 2011-07-22) and RICH on 340 in a row (2015-10-16 to 2022-04-14) say what the window held, not when to act. The useful information came when the class moved: 2013 to
   2015, 2022 and 2026.
4. **Within a year, a lower price was the best guide.** The entry price and the EPP gap ranked the returns the right way in 14 of 17 years, the P/E percentile in 13, the adjusted gap in 14. The proxy composite, which is built from the
   signals alone, did so in 8 of 17: the software, support, services and margin signals added nothing.
5. **CHEAP worked best when EPS was not at a record.** With the EPS in use below its high, 108 of 110 CHEAP calls were right (median +48%); at a record, 130 of 191 (+24%). RICH shows no such split worth using (52% and 43%).
6. **The panic floor worked in crises only.** Below the EPP floor SAP beat the index on 50 of 52 dates of 2008, all 9 of 2010 and all 23 of 2022, but on none of 43 in 2012 and on 21 of 53 in 2009.
7. **One-off items in the anchor decided classes three times:** the TomorrowNow provision (2012, CHEAP on €2.89), the venture gains (2022, CHEAP on €4.46) and the venture losses (2023, RICH on €1.95). The first and third were wrong calls, the
   second a right one for the wrong reason. Hypothesis to test elsewhere: show the class on EPS without results from equity holdings and litigation beside the main one, and act only where both agree.

The two-year windows overlap, so 886 dates hold about eight independent ones.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 301 | 238 (79%) | 62% | +39.7% | +13.8 | 68% |
| FAIR | 92 | 42 (46%) | 41% | +27.6% | +7.5 | 58% |
| RICH | 493 | 237 (48%) | 37% | +19.9% | -0.5 | 49% |
| All | 886 | 517 (58%) |  | +26.1% | +4.2 | 57% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 23.80-39.93 | 52/0/0 | +10.4% | +17.2 | 12 | 51 of 52 |
| 2009 | 25.00-35.26 | 53/0/0 | +45.4% | -2.3 | 39 | 45 of 53 |
| 2010 | 31.31-38.37 | 52/0/0 | +52.7% | +21.1 | 45 | 50 of 52 |
| 2011 | 34.26-45.85 | 44/8/0 | +44.5% | +10.2 | 50 | 52 of 52 |
| 2012 | 42.19-61.23 | 50/2/0 | +16.4% | -27.6 | 3 | 3 of 52 |
| 2013 | 53.51-64.80 | 3/34/16 | +16.6% | -13.9 | 0 | 26 of 53 |
| 2014 | 51.87-61.00 | 15/27/9 | +32.9% | +19.9 | 27 | 28 of 51 |
| 2015 | 54.53-74.85 | 1/15/37 | +44.5% | +23.4 | 52 | 2 of 53 |
| 2016 | 65.29-82.81 | 0/0/52 | +30.9% | -5.4 | 22 | 29 of 52 |
| 2017 | 83.66-98.85 | 0/0/52 | +23.2% | +0.2 | 5 | 25 of 52 |
| 2018 | 82.47-106.00 | 0/0/52 | +28.1% | +12.9 | 22 | 11 of 52 |
| 2019 | 86.44-124.16 | 0/0/52 | +8.2% | -39.6 | 0 | 52 of 52 |
| 2020 | 91.26-139.76 | 0/0/53 | -9.5% | -50.4 | 0 | 53 of 53 |
| 2021 | 101.78-128.98 | 0/0/52 | +8.1% | +5.1 | 1 | 11 of 52 |
| 2022 | 81.06-121.28 | 31/5/16 | +103.8% | +65.0 | 49 | 31 of 52 |
| 2023 | 102.34-148.18 | 0/1/51 | +104.5% | +66.3 | 52 | 0 of 52 |
| 2024 | 137.08-242.00 | 0/0/51 | -6.2% | -42.8 | 3 | 48 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 252 | +38.0% | +9.0 | 64% |
| tier ACCUMULATE | 100 | +43.9% | +20.6 | 90% |
| tier WATCHLIST | 74 | +23.1% | +2.3 | 51% |
| tier AVOID | 460 | +18.2% | -2.3 | 46% |
| price below the EPP floor | 180 | +25.7% | +6.0 | 57% |
| price above the EPP floor | 706 | +26.1% | +3.7 | 57% |
| CHEAP on the highest EPS of the history | 191 | +24.1% | +4.2 | 55% |
| CHEAP on a lower EPS | 110 | +47.5% | +19.9 | 92% |
| label holds in every robustness variant | 670 | +21.2% | +0.2 | 51% |
| label changes in some variant | 216 | +39.8% | +17.2 | 75% |
