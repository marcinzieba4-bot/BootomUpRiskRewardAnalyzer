# FDX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 FDX weekly dates from 2008-01-04 to 2009-12-31 (2010-2013 is a section of its own below), all FedEx Corporation (NYSE: FDX). They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (4ac9bd80e, 0190076b6,
0a4b9ddc5, 416f300f8). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY), FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY. The tables come from `retro/generators/fdx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 48 | +0.5% | -12.7% to +58.0% | 9 | 43 | -3.5% | 45 |
| class FAIR, legacy tier ACCUMULATE (2008-08-08 to 2008-09-19) | 4 | -6.4% | -7.7% to -2.2% | 0 | 3 | -7.8% | 4 |
| FY08E $6.55 (2008-01-04 to 2008-06-13) | 24 | -3.3% | -12.7% to +5.6% | 0 | 24 | -22.0% | 24 |
| FY09E $5 (2008-06-19 to 2008-12-05) | 25 | +1.7% | -7.7% to +58.0% | 6 | 19 | +4.7% | 22 |
| FY09E $4.12 (2008-12-12 to 2008-12-26) | 3 | +54.0% | +47.8% to +54.7% | 3 | 3 | +38.1% | 3 |
| latest print Q2 FY08 (2008-01-04 to 2008-03-14) | 11 | -2.8% | -12.7% to +4.9% | 0 | 11 | -24.8% | 11 |
| latest print Q3 FY08 (2008-03-20 to 2008-06-13) | 13 | -3.9% | -9.7% to +5.6% | 0 | 13 | -19.2% | 13 |
| latest print Q4 FY08 (2008-06-19 to 2008-09-12) | 13 | -1.8% | -7.0% to +7.9% | 0 | 13 | +0.2% | 13 |
| latest print Q1 FY09 (2008-09-19 to 2008-12-12) | 13 | +35.6% | -7.7% to +58.0% | 7 | 7 | +28.4% | 10 |
| latest print Q2 FY09 (2008-12-19 to 2008-12-26) | 2 | +54.0% | +47.8% to +54.0% | 2 | 2 | +39.4% | 2 |

3y (52 dates with one): 0 of 52 cleared, 23 beat SPY; range -17.4% to +46.0%
1-year total returns: -58.4% to +44.1%. 2-year return less SPY: -14.6 to +19.5 points.
Deepest fall inside the two years: -65.3% to -46.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 13 | +85.9% | +45.7% to +150.6% | 13 | 13 | +68.7% | 13 |
| class RICH, legacy tier BUY (2009-04-03 to 2009-06-12) | 11 | +75.2% | +58.7% to +91.8% | 11 | 11 | +61.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-06-18 to 2009-07-10) | 3 | +79.4% | +69.2% to +79.5% | 3 | 3 | +63.7% | 0 |
| class RICH, legacy tier WATCHLIST (2009-06-26 to 2009-07-17) | 2 | +67.5% | +54.0% to +67.5% | 2 | 2 | +59.7% | 0 |
| class RICH, legacy tier AVOID (2009-07-24 to 2009-12-31) | 24 | +1.6% | -7.0% to +44.2% | 1 | 2 | +15.9% | 22 |
| FY09E $4.12 (2009-01-02 to 2009-06-12) | 24 | +78.4% | +45.7% to +150.6% | 24 | 24 | +64.9% | 13 |
| FY10E $3.76 (2009-06-18 to 2009-12-11) | 26 | +7.6% | -7.0% to +79.5% | 6 | 7 | +21.5% | 19 |
| FY10E $3.6 (2009-12-18 to 2009-12-31) | 3 | +1.2% | +1.1% to +4.0% | 0 | 0 | +3.4% | 3 |
| latest print Q2 FY09 (2009-01-02 to 2009-03-13) | 11 | +79.4% | +45.7% to +150.6% | 11 | 11 | +66.9% | 11 |
| latest print Q3 FY09 (2009-03-20 to 2009-06-12) | 13 | +75.6% | +58.7% to +115.3% | 13 | 13 | +63.5% | 2 |
| latest print Q4 FY09 (2009-06-18 to 2009-09-11) | 13 | +29.5% | -3.8% to +79.5% | 6 | 7 | +36.3% | 6 |
| latest print Q1 FY10 (2009-09-18 to 2009-12-11) | 13 | -4.2% | -7.0% to +17.2% | 0 | 0 | +13.7% | 13 |
| latest print Q2 FY10 (2009-12-18 to 2009-12-31) | 3 | +1.2% | +1.1% to +4.0% | 0 | 0 | +3.4% | 3 |

3y (53 dates with one): 25 of 53 cleared, 23 beat SPY; range +2.4% to +152.2%
1-year total returns: +6.6% to +144.4%. 2-year return less SPY: -22.2 to +63.0 points.
Deepest fall inside the two years: -46.8% to -26.7%.

## What the labels suggest (hypotheses only)

- **The call held on 84 of 105 dates: CHEAP 58 of 61, FAIR 4 of 4, RICH 22 of 40.** But 36 of the 58 held CHEAP dates only beat SPY and missed the hurdle: a buyer of January to mid-September 2008 earned
  -13% to +8% in two years, after a fall of up to 65%.
- **The turn to RICH came too early.** The 18 missed RICH dates run from 2009-04-03 to 2009-08-14 ($45-66). The first 17 of them, to 2009-07-24, all cleared the hurdle (+44% to +92%). BASE took revenue falling
  14 to 20% as the trend of the next two years, while much of that fall was price: the U.S. domestic yield fell 12 to 19% (fuel surcharges, weights and rates) and U.S. domestic packages less than 1%, though
  International Priority packages fell 12 to 13%.
- **The tier was right where the class was wrong.** From April to mid-June 2009 the tier stayed BUY beside a RICH class, and all 11 dates cleared the hurdle. The tier reads the price against BEAR and BULL and was
  not moved by the signals. BUY as a whole: 33 of 72 cleared, 67 of 72 beat SPY.
- **From late September 2009 RICH and AVOID agreed and held.** From 2009-09-18, at $73 to $88, the two-year returns were -7% to +17%, behind SPY on every date.
- **Distance to the panic floor ordered the dates.** More than 10% under it, 13 of 13 dates cleared the hurdle (median +92%); up to 10% under, 16 of 35 (+30%); up to 20% above, 9 of 29 (+2%); further above,
  1 of 28 (+1%). Its rank correlation with the two-year return is -0.51 and with the return over SPY -0.74.
- **The signals pointed the wrong way** (rank correlation of the proxy composite with the two-year return -0.50): highest in spring 2008, lowest from March to mid-December 2009.
- **Three years were kinder only to 2009:** 25 of its 53 dates cleared the three-year hurdle, none of 2008's 52.

**What could be used from this, once tested elsewhere:** when class and tier disagree in a slump, look at the distance to the panic floor before trusting a RICH that rests on falling reported revenue; and check
whether a revenue fall is volume or price (here fuel surcharges). Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations).
They are not evidence for a rule.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-25, only after the models, validation outputs, README section and firewall result were committed and pushed (2dd8a6446, adf559935, d4a317ad6).
Labels and hypotheses, as above. Every date has its four horizons. The tables come from `retro/generators/fdx/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-06-11) | 23 | +7.1% | -5.0% to +24.6% | 0 | 0 | +1.3% | 23 |
| class CHEAP, legacy tier ACCUMULATE (2010-06-17 to 2010-11-26) | 19 | +6.8% | -1.4% to +18.3% | 0 | 0 | +3.1% | 0 |
| class CHEAP, legacy tier BUY (2010-07-02 to 2010-07-16) | 3 | +24.6% | +24.2% to +29.6% | 0 | 0 | +14.8% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-10-15 to 2010-11-05) | 2 | +4.3% | +2.3% to +4.3% | 0 | 0 | -1.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-12-03 to 2010-12-31) | 5 | -1.7% | -6.1% to +0.8% | 0 | 0 | -3.9% | 0 |
| FY10E $3.6 (2010-01-08 to 2010-03-12) | 10 | +14.9% | +1.7% to +24.6% | 0 | 0 | +5.1% | 10 |
| FY10E $3.7 (2010-03-19 to 2010-06-11) | 13 | +3.3% | -5.0% to +8.7% | 0 | 0 | -4.6% | 13 |
| FY11E $4.7 (2010-06-17 to 2010-09-10) | 13 | +12.0% | +5.8% to +29.6% | 0 | 0 | +6.8% | 0 |
| FY11E $5.03 (2010-09-17 to 2010-12-10) | 13 | +2.3% | -6.1% to +9.8% | 0 | 0 | +0.6% | 0 |
| FY11E $5.15 (2010-12-17 to 2010-12-31) | 3 | -1.1% | -1.7% to +0.8% | 0 | 0 | -3.7% | 0 |
| latest print Q2 FY10 (2010-01-08 to 2010-03-12) | 10 | +14.9% | +1.7% to +24.6% | 0 | 0 | +5.1% | 10 |
| latest print Q3 FY10 (2010-03-19 to 2010-06-11) | 13 | +3.3% | -5.0% to +8.7% | 0 | 0 | -4.6% | 13 |
| latest print Q4 FY10 (2010-06-17 to 2010-09-10) | 13 | +12.0% | +5.8% to +29.6% | 0 | 0 | +6.8% | 0 |
| latest print Q1 FY11 (2010-09-17 to 2010-12-10) | 13 | +2.3% | -6.1% to +9.8% | 0 | 0 | +0.6% | 0 |
| latest print Q2 FY11 (2010-12-17 to 2010-12-31) | 3 | -1.1% | -1.7% to +0.8% | 0 | 0 | -3.7% | 0 |

3y (52 dates with one): 7 of 52 cleared, 6 beat SPY; range +2.1% to +59.2%
1-year total returns: -20.4% to +35.8%. 2-year return less SPY: -31.0 to -5.9 points.
Deepest fall inside the two years: -33.9% to -33.9%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-06-17) | 9 | +15.0% | +2.8% to +20.5% | 0 | 1 | +1.3% | 6 |
| class RICH, legacy tier AVOID (2011-01-14 to 2011-06-03) | 15 | +6.7% | -0.9% to +21.4% | 0 | 0 | -0.5% | 15 |
| class CHEAP, legacy tier BUY (2011-06-23 to 2011-12-30) | 26 | +61.6% | +4.9% to +81.8% | 22 | 19 | +28.6% | 22 |
| class CHEAP, legacy tier ACCUMULATE (2011-07-01 to 2011-07-08) | 2 | +3.6% | +2.4% to +3.6% | 0 | 0 | -2.0% | 0 |
| FY11E $5.15 (2011-01-07 to 2011-03-11) | 10 | +13.9% | +2.8% to +20.5% | 0 | 1 | -1.3% | 9 |
| FY11E $4.92 (2011-03-18 to 2011-06-17) | 14 | +7.6% | -0.9% to +21.4% | 0 | 0 | +1.4% | 12 |
| FY12E $6.6 (2011-06-23 to 2011-09-16) | 13 | +34.2% | +2.4% to +50.2% | 7 | 4 | +16.5% | 7 |
| FY12E $6.5 (2011-09-23 to 2011-12-30) | 15 | +68.8% | +53.8% to +81.8% | 15 | 15 | +28.8% | 15 |
| latest print Q2 FY11 (2011-01-07 to 2011-03-11) | 10 | +13.9% | +2.8% to +20.5% | 0 | 1 | -1.3% | 9 |
| latest print Q3 FY11 (2011-03-18 to 2011-06-17) | 14 | +7.6% | -0.9% to +21.4% | 0 | 0 | +1.4% | 12 |
| latest print Q4 FY11 (2011-06-23 to 2011-09-16) | 13 | +34.2% | +2.4% to +50.2% | 7 | 4 | +16.5% | 7 |
| latest print Q1 FY12 (2011-09-23 to 2011-12-09) | 12 | +69.1% | +53.8% to +81.8% | 12 | 12 | +29.3% | 12 |
| latest print Q2 FY12 (2011-12-16 to 2011-12-30) | 3 | +68.8% | +66.1% to +72.7% | 3 | 3 | +28.5% | 3 |

3y (52 dates with one): 37 of 52 cleared, 46 beat SPY; range +36.7% to +141.2%
1-year total returns: -8.8% to +26.2%. 2-year return less SPY: -24.0 to +22.5 points.
Deepest fall inside the two years: -33.9% to -15.8%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-09-28) | 16 | +69.2% | +63.5% to +90.3% | 16 | 16 | +48.4% | 16 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-13 to 2012-12-07) | 28 | +54.7% | +37.5% to +105.0% | 28 | 27 | +35.8% | 28 |
| class FAIR, legacy tier ACCUMULATE (2012-10-12 to 2012-12-28) | 8 | +88.2% | +70.9% to +96.6% | 8 | 8 | +59.1% | 0 |
| FY12E $6.5 (2012-01-06 to 2012-03-16) | 11 | +48.1% | +37.5% to +63.6% | 11 | 10 | +23.4% | 11 |
| FY12E $6.47 (2012-03-23 to 2012-06-15) | 13 | +54.7% | +44.8% to +70.5% | 13 | 13 | +37.2% | 13 |
| FY13E $7.15 (2012-06-20 to 2012-09-14) | 13 | +69.2% | +63.5% to +76.7% | 13 | 13 | +48.4% | 13 |
| FY13E $6.4 (2012-09-19 to 2012-12-28) | 15 | +90.3% | +70.9% to +105.0% | 15 | 15 | +62.6% | 7 |
| latest print Q2 FY12 (2012-01-06 to 2012-03-16) | 11 | +48.1% | +37.5% to +63.6% | 11 | 10 | +23.4% | 11 |
| latest print Q3 FY12 (2012-03-23 to 2012-06-15) | 13 | +54.7% | +44.8% to +70.5% | 13 | 13 | +37.2% | 13 |
| latest print Q4 FY12 (2012-06-20 to 2012-09-14) | 13 | +69.2% | +63.5% to +76.7% | 13 | 13 | +48.4% | 13 |
| latest print Q1 FY13 (2012-09-19 to 2012-12-14) | 13 | +90.3% | +70.9% to +105.0% | 13 | 13 | +62.6% | 7 |
| latest print Q2 FY13 (2012-12-20 to 2012-12-28) | 2 | +96.1% | +88.2% to +96.1% | 2 | 2 | +64.8% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +60.2% to +110.6%
1-year total returns: +3.7% to +61.7%. 2-year return less SPY: -1.3 to +54.0 points.
Deepest fall inside the two years: -15.8% to -15.8%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2013-01-04 to 2013-01-04) | 1 | +83.1% | +83.1% to +83.1% | 1 | 1 | +57.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-01-11 to 2013-09-13) | 23 | +74.4% | +38.6% to +83.4% | 23 | 23 | +61.2% | 0 |
| class RICH, legacy tier WATCHLIST (2013-02-08 to 2013-06-14) | 9 | +69.9% | +61.8% to +86.5% | 9 | 9 | +47.5% | 0 |
| class RICH, legacy tier AVOID (2013-03-15 to 2013-12-31) | 19 | +21.9% | +4.9% to +60.2% | 4 | 10 | +27.0% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2013-06-20 to 2013-06-20) | 1 | +85.4% | +85.4% to +85.4% | 1 | 1 | +73.9% | 1 |
| FY13E $6.4 (2013-01-04 to 2013-03-15) | 11 | +69.2% | +60.2% to +83.1% | 11 | 11 | +47.5% | 0 |
| FY13E $6.1 (2013-03-21 to 2013-06-14) | 13 | +81.3% | +69.0% to +86.5% | 13 | 13 | +66.4% | 0 |
| FY14E $6.85 (2013-06-20 to 2013-12-13) | 26 | +38.6% | +5.8% to +85.4% | 14 | 20 | +53.3% | 7 |
| FY14E $6.92 (2013-12-19 to 2013-12-31) | 3 | +5.5% | +4.9% to +6.6% | 0 | 0 | +15.5% | 3 |
| latest print Q2 FY13 (2013-01-04 to 2013-03-15) | 11 | +69.2% | +60.2% to +83.1% | 11 | 11 | +47.5% | 0 |
| latest print Q3 FY13 (2013-03-21 to 2013-06-14) | 13 | +81.3% | +69.0% to +86.5% | 13 | 13 | +66.4% | 0 |
| latest print Q4 FY13 (2013-06-20 to 2013-09-13) | 13 | +58.4% | +38.6% to +85.4% | 13 | 13 | +58.1% | 1 |
| latest print Q1 FY14 (2013-09-19 to 2013-12-13) | 13 | +21.9% | +5.8% to +35.4% | 1 | 7 | +27.0% | 6 |
| latest print Q2 FY14 (2013-12-19 to 2013-12-31) | 3 | +5.5% | +4.9% to +6.6% | 0 | 0 | +15.5% | 3 |

3y (53 dates with one): 28 of 53 cleared, 44 beat SPY; range +23.0% to +84.7%
1-year total returns: +22.2% to +55.9%. 2-year return less SPY: -11.9 to +53.3 points.
Deepest fall inside the two years: -23.9% to -10.0%.

## What the 2010-2013 labels suggest (hypotheses only)

- **The call held on 120 of 209 dates: CHEAP 67 of 97, FAIR 6 of 46, RICH 47 of 66.** By year: 23 of 52, 43 of 52, 44 of 52, 10 of 53.
- **CHEAP was right from August 2011, wrong before.** The 62 dates from 2011-08-05 to 2012-10-05 all held (+34% to +90%, bought at $67 to $95). The 30 from June 2010 to July 2011 all missed, returning -1% to +30%
  and lagging SPY: BASE carried forward revenue growth of 12 to 20% that came from the rebound and fuel surcharges.
- **The model stepped off too early again.** From 2012-10-12 to 2013-09-13 it said FAIR or RICH on 44 of 49 dates. All 49 cleared the hurdle. Revenue growth of 2 to 5% held BASE
  down, and no rule reads a cost programme before a guide carries it. It repeats the early turn of April to July 2009.
- **RICH held where the price stood far above the floor.** The 38 RICH dates from January 2010 to June 2011, all 30% or more above it, returned -5% to +25% and all held; the six from
  2013-11-29, 44% or more above it, returned +5% to +20%.
- **Distance to the panic floor ordered the dates better than the class.** At or under the floor 58 of 60 dates cleared the hurdle (median +65%); up to 20% above, 51 of 64 (+66%); 20 to 40% above, 3 of 53 (+8%);
  further above, 0 of 32 (+7%). Rank correlation with the two-year return -0.70, and -0.59 with the return over SPY (2008-2009: -0.51 and -0.74).
- **The adjusted gap, which sets the class, did not order the dates** (rank correlation 0.02). The proxy composite again pointed the wrong way (-0.58; 2008-2009: -0.50): operating signals were best in 2010, before the
  weakest returns.
- **BUY did best among the tiers:** 38 of 45 cleared (median +64%), against ACCUMULATE 38 of 59, WATCHLIST 32 of 48 and AVOID 4 of 57.

**What could be used from this, once tested elsewhere:** for this cyclical, weigh the distance to the panic floor above the class, and distrust a class that rests on peak or trough reported revenue growth. The floor
pattern now holds in both ranges, but on one stock with overlapping two-year windows (perhaps four to six independent observations in six years). It is not evidence for a rule, and nothing here goes back into the method.
