# SAP: findings (HINDSIGHT), 2008-2009 and 2010-2013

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
