# FDX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 FDX weekly dates from 2008-01-04 to 2009-12-31 (2010-2013, 2014-2017 and 2018-2021 are sections of their own below), all FedEx Corporation (NYSE: FDX). They are **labels and hypotheses**: never feed them back into the method or the fact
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

# 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, scored on 2026-12-25, only after the models, validation outputs, README section and firewall result were committed and pushed (ac94e2e1e, 51a3b2fc1).
Labels and hypotheses, as above. Every date has its four horizons. The tables come from `retro/generators/fdx/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +9.8% | -8.5% to +25.6% | 0 | 16 | +3.7% | 35 |
| FY14E $6.92 (2014-01-10 to 2014-03-14) | 10 | +0.9% | -8.5% to +6.7% | 0 | 0 | +19.1% | 10 |
| FY14E $6.67 (2014-03-20 to 2014-06-13) | 13 | +21.3% | +15.3% to +25.6% | 0 | 13 | +14.3% | 0 |
| FY15E $8.75 (2014-06-19 to 2014-12-26) | 28 | +9.3% | -2.2% to +14.0% | 0 | 3 | +0.1% | 25 |
| latest print Q2 FY14 (2014-01-10 to 2014-03-14) | 10 | +0.9% | -8.5% to +6.7% | 0 | 0 | +19.1% | 10 |
| latest print Q3 FY14 (2014-03-20 to 2014-06-13) | 13 | +21.3% | +15.3% to +25.6% | 0 | 13 | +14.3% | 0 |
| latest print Q4 FY14 (2014-06-19 to 2014-09-12) | 13 | +9.3% | -2.2% to +13.7% | 0 | 2 | +2.0% | 11 |
| latest print Q1 FY15 (2014-09-18 to 2014-12-12) | 13 | +8.5% | +1.4% to +14.0% | 0 | 0 | -6.4% | 13 |
| latest print Q2 FY15 (2014-12-18 to 2014-12-26) | 2 | +14.0% | +10.4% to +14.0% | 0 | 1 | -7.8% | 1 |

3y (51 dates with one): 0 of 51 cleared, 45 beat SPY; range +24.9% to +51.7%
1-year total returns: -17.4% to +33.5%. 2-year return less SPY: -15.1 to +10.2 points.
Deepest fall inside the two years: -33.4% to -27.2%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-08-07) | 31 | +12.9% | +6.7% to +31.6% | 0 | 8 | +1.7% | 23 |
| class FAIR, legacy tier WATCHLIST (2015-07-24 to 2015-12-31) | 18 | +43.2% | +27.9% to +69.7% | 16 | 18 | +27.9% | 11 |
| class CHEAP, legacy tier ACCUMULATE (2015-09-25 to 2015-12-11) | 3 | +57.7% | +53.9% to +67.7% | 3 | 3 | +35.3% | 3 |
| class CHEAP, legacy tier WATCHLIST (2015-12-18 to 2015-12-18) | 1 | +66.7% | +66.7% to +66.7% | 1 | 1 | +39.8% | 1 |
| FY15E $8.75 (2015-01-02 to 2015-03-13) | 11 | +10.5% | +6.7% to +15.7% | 0 | 0 | -4.2% | 11 |
| FY15E $8.88 (2015-03-19 to 2015-06-12) | 13 | +12.7% | +10.9% to +19.0% | 0 | 1 | +2.4% | 12 |
| FY16E $10.8 (2015-06-18 to 2015-09-11) | 13 | +28.7% | +19.3% to +46.6% | 4 | 13 | +13.3% | 6 |
| FY16E $10.7 (2015-09-17 to 2015-12-31) | 16 | +47.9% | +34.2% to +69.7% | 16 | 16 | +30.0% | 9 |
| latest print Q2 FY15 (2015-01-02 to 2015-03-13) | 11 | +10.5% | +6.7% to +15.7% | 0 | 0 | -4.2% | 11 |
| latest print Q3 FY15 (2015-03-19 to 2015-06-12) | 13 | +12.7% | +10.9% to +19.0% | 0 | 1 | +2.4% | 12 |
| latest print Q4 FY15 (2015-06-18 to 2015-09-11) | 13 | +28.7% | +19.3% to +46.6% | 4 | 13 | +13.3% | 6 |
| latest print Q1 FY16 (2015-09-17 to 2015-12-11) | 13 | +45.8% | +34.2% to +67.7% | 13 | 13 | +28.4% | 8 |
| latest print Q2 FY16 (2015-12-18 to 2015-12-31) | 3 | +69.3% | +66.7% to +69.7% | 3 | 3 | +39.3% | 1 |

3y (53 dates with one): 12 of 53 cleared, 48 beat SPY; range +5.9% to +74.7%
1-year total returns: -27.7% to +37.3%. 2-year return less SPY: -9.8 to +34.7 points.
Deepest fall inside the two years: -33.4% to -17.3%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2016-01-08 to 2016-11-18) | 26 | +48.7% | +23.2% to +104.0% | 20 | 20 | +45.8% | 20 |
| class CHEAP, legacy tier BUY (2016-01-15 to 2016-02-19) | 4 | +116.8% | +89.2% to +117.3% | 4 | 4 | +67.1% | 4 |
| class FAIR, legacy tier ACCUMULATE (2016-03-04 to 2016-12-30) | 4 | +70.0% | -15.0% to +73.6% | 2 | 2 | +52.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-03-18 to 2016-12-16) | 18 | +53.8% | -4.1% to +65.0% | 14 | 14 | +36.8% | 4 |
| FY16E $10.7 (2016-01-08 to 2016-03-11) | 10 | +90.9% | +70.0% to +117.3% | 10 | 10 | +62.9% | 8 |
| FY16E $10.8 (2016-03-18 to 2016-06-17) | 14 | +55.1% | +43.3% to +65.0% | 14 | 14 | +40.7% | 2 |
| FY17E $12 (2016-06-23 to 2016-09-16) | 13 | +50.1% | +48.0% to +63.3% | 13 | 13 | +46.9% | 13 |
| FY17E $11.1 (2016-09-22 to 2016-12-16) | 13 | +24.4% | -4.1% to +44.8% | 3 | 3 | +38.9% | 5 |
| FY17E $11.2 (2016-12-22 to 2016-12-30) | 2 | -12.3% | -15.0% to -12.3% | 0 | 0 | +28.2% | 0 |
| latest print Q2 FY16 (2016-01-08 to 2016-03-11) | 10 | +90.9% | +70.0% to +117.3% | 10 | 10 | +62.9% | 8 |
| latest print Q3 FY16 (2016-03-18 to 2016-06-17) | 14 | +55.1% | +43.3% to +65.0% | 14 | 14 | +40.7% | 2 |
| latest print Q4 FY16 (2016-06-23 to 2016-09-16) | 13 | +50.1% | +48.0% to +63.3% | 13 | 13 | +46.9% | 13 |
| latest print Q1 FY17 (2016-09-22 to 2016-12-16) | 13 | +24.4% | -4.1% to +44.8% | 3 | 3 | +38.9% | 5 |
| latest print Q2 FY17 (2016-12-22 to 2016-12-30) | 2 | -12.3% | -15.0% to -12.3% | 0 | 0 | +28.2% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -18.8% to +48.7%
1-year total returns: +11.7% to +50.4%. 2-year return less SPY: -27.5 to +64.1 points.
Deepest fall inside the two years: -44.3% to -13.2%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2017-01-06 to 2017-04-21) | 6 | -2.4% | -11.3% to +9.7% | 0 | 0 | +22.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2017-01-20 to 2017-09-15) | 10 | -19.6% | -24.0% to -2.4% | 0 | 0 | -7.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-01-27 to 2017-06-16) | 17 | -5.6% | -21.8% to +0.1% | 0 | 0 | +12.7% | 0 |
| class CHEAP, legacy tier BUY (2017-07-28 to 2017-08-25) | 4 | -18.5% | -24.6% to -13.6% | 0 | 0 | -5.7% | 0 |
| class RICH, legacy tier AVOID (2017-09-21 to 2017-12-29) | 15 | -29.8% | -38.8% to -22.9% | 0 | 0 | -21.7% | 15 |
| FY17E $11.2 (2017-01-06 to 2017-03-17) | 11 | -5.2% | -11.3% to -2.4% | 0 | 0 | +18.2% | 0 |
| FY17E $11.1 (2017-03-23 to 2017-06-16) | 13 | -4.7% | -21.8% to +9.7% | 0 | 0 | +11.9% | 0 |
| FY18E $13.6 (2017-06-22 to 2017-09-15) | 13 | -20.8% | -24.6% to -13.6% | 0 | 0 | -7.3% | 0 |
| FY18E $12.4 (2017-09-21 to 2017-12-15) | 13 | -29.3% | -33.6% to -22.9% | 0 | 0 | -21.6% | 13 |
| FY18E $13 (2017-12-21 to 2017-12-29) | 2 | -36.9% | -38.8% to -36.9% | 0 | 0 | -33.2% | 2 |
| latest print Q2 FY17 (2017-01-06 to 2017-03-17) | 11 | -5.2% | -11.3% to -2.4% | 0 | 0 | +18.2% | 0 |
| latest print Q3 FY17 (2017-03-23 to 2017-06-16) | 13 | -4.7% | -21.8% to +9.7% | 0 | 0 | +11.9% | 0 |
| latest print Q4 FY17 (2017-06-22 to 2017-09-15) | 13 | -20.8% | -24.6% to -13.6% | 0 | 0 | -7.3% | 0 |
| latest print Q1 FY18 (2017-09-21 to 2017-12-15) | 13 | -29.3% | -33.6% to -22.9% | 0 | 0 | -21.6% | 13 |
| latest print Q2 FY18 (2017-12-21 to 2017-12-29) | 2 | -36.9% | -38.8% to -36.9% | 0 | 0 | -33.2% | 2 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -47.5% to +37.9%
1-year total returns: -35.9% to +48.7%. 2-year return less SPY: -62.6 to -18.5 points.
Deepest fall inside the two years: -49.6% to -44.3%.

## What the 2014-2017 labels suggest (hypotheses only)

- **The call held on 116 of 208 dates: CHEAP 28 of 48, FAIR 15 of 63, RICH 73 of 97.** By year: 35 of 51, 38 of 53, 28 of 52, 15 of 52.
- **RICH and AVOID never missed the hurdle test:** none of the 97 dates earned 15% a year (-39% to +32%). The 24 that failed did so by beating SPY, not by clearing the hurdle.
- **CHEAP split by what drove it.** The 28 dates that held (September 2015 to 2016-10-07, $127 to $175) returned +39% to +117%. The other 20 (2016-10-14 to 2017-09-15, $170 to $219) returned -25% to +32%, and all lie in the
  year in which TNT Express's acquired revenue counted as growth and lifted BASE to about 20% a year. The sensitivity made before any outcome shows that all 23 of that year's CHEAP dates leave the class once the TNT Express
  segment is taken out.
- **2017 was missed until late September.** All 37 FAIR and CHEAP dates to 2017-09-15 returned -25% to +10%, behind SPY by 18 points or more. RICH came back on 2017-09-21, when reported growth fell to 4.3%, and held on
  all 15 dates (-39% to -23%).
- **FAIR was too cautious on the way up, too kind at the top:** 32 of 63 dates cleared the hurdle, all of them between August 2015 and June 2016.
- **Distance to the panic floor ordered the dates again.** At or under it 13 of 13 dates cleared the hurdle (median +89%); up to 20% above, 45 of 64 (+46%); 20 to 40% above, 2 of 84 (+1%); further above, 0 of 47 (+11%).
  Rank correlation with the two-year return -0.63, and -0.58 with the return over SPY (2008-2009: -0.51 and -0.74; 2010-2013: -0.70 and -0.59).
- **The adjusted gap ordered them weakly** (rank correlation 0.22), and the proxy composite pointed slightly the wrong way for the third range running (-0.15).

**What could be used from this, once tested elsewhere:** before trusting a CHEAP on a company that has just made a large acquisition, take the acquired revenue out of the growth figure; and, as in both earlier ranges, weigh
the distance to the panic floor above the class. The floor pattern now holds in three ranges of one stock with overlapping two-year windows (perhaps six to eight independent observations in ten years). It is not evidence for a
rule, and nothing here goes back into the method.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-25, only after the models, validation outputs, README section and firewall result were committed and pushed (4b23ae784, 2a321a1f1, 0daf8f51f, 4947ab77e).
Labels and hypotheses, as above. Every date has its four horizons. The tables come from `retro/generators/fdx/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-06-15) | 13 | -40.5% | -62.0% to -31.7% | 0 | 0 | -36.3% | 13 |
| class FAIR, legacy tier WATCHLIST (2018-03-22 to 2018-06-01) | 11 | -48.3% | -51.4% to -46.8% | 0 | 0 | -38.2% | 0 |
| class CHEAP, legacy tier BUY (2018-06-21 to 2018-12-28) | 28 | +7.8% | -42.1% to +75.8% | 5 | 6 | -35.8% | 6 |
| FY18E $13 (2018-01-05 to 2018-03-16) | 11 | -40.5% | -62.0% to -31.7% | 0 | 0 | -35.4% | 11 |
| FY18E $15.2 (2018-03-22 to 2018-06-15) | 13 | -47.6% | -51.4% to -40.6% | 0 | 0 | -39.0% | 2 |
| FY19E $17.3 (2018-06-21 to 2018-09-14) | 13 | -27.0% | -42.1% to -5.4% | 0 | 0 | -39.7% | 0 |
| FY19E $17.5 (2018-09-19 to 2018-12-14) | 13 | +26.1% | +2.1% to +57.9% | 3 | 4 | -24.8% | 4 |
| FY19E $16.1 (2018-12-20 to 2018-12-28) | 2 | +75.8% | +68.7% to +75.8% | 2 | 2 | +16.6% | 2 |
| latest print Q2 FY18 (2018-01-05 to 2018-03-16) | 11 | -40.5% | -62.0% to -31.7% | 0 | 0 | -35.4% | 11 |
| latest print Q3 FY18 (2018-03-22 to 2018-06-15) | 13 | -47.6% | -51.4% to -40.6% | 0 | 0 | -39.0% | 2 |
| latest print Q4 FY18 (2018-06-21 to 2018-09-14) | 13 | -27.0% | -42.1% to -5.4% | 0 | 0 | -39.7% | 0 |
| latest print Q1 FY19 (2018-09-19 to 2018-12-14) | 13 | +26.1% | +2.1% to +57.9% | 3 | 4 | -24.8% | 4 |
| latest print Q2 FY19 (2018-12-20 to 2018-12-28) | 2 | +75.8% | +68.7% to +75.8% | 2 | 2 | +16.6% | 2 |

3y (52 dates with one): 2 of 52 cleared, 0 beat SPY; range -6.3% to +66.4%
1-year total returns: -38.7% to -2.4%. 2-year return less SPY: -64.0 to +21.3 points.
Deepest fall inside the two years: -65.9% to -47.9%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +59.5% | +36.3% to +107.4% | 52 | 44 | +56.9% | 52 |
| FY19E $16.1 (2019-01-04 to 2019-03-15) | 11 | +47.5% | +36.3% to +57.1% | 11 | 7 | +10.4% | 11 |
| FY19E $15.5 (2019-03-21 to 2019-06-21) | 14 | +76.7% | +47.8% to +107.4% | 14 | 13 | +31.0% | 14 |
| FY20E $15.5 (2019-06-27 to 2019-09-13) | 12 | +79.1% | +53.5% to +88.1% | 12 | 12 | +64.3% | 12 |
| FY20E $12 (2019-09-19 to 2019-12-13) | 13 | +55.7% | +48.7% to +71.0% | 13 | 10 | +72.7% | 13 |
| FY20E $10.9 (2019-12-19 to 2019-12-27) | 2 | +74.0% | +71.6% to +74.0% | 2 | 2 | +81.5% | 2 |
| latest print Q2 FY19 (2019-01-04 to 2019-03-15) | 11 | +47.5% | +36.3% to +57.1% | 11 | 7 | +10.4% | 11 |
| latest print Q3 FY19 (2019-03-21 to 2019-06-21) | 14 | +76.7% | +47.8% to +107.4% | 14 | 13 | +31.0% | 14 |
| latest print Q4 FY19 (2019-06-27 to 2019-09-13) | 12 | +79.1% | +53.5% to +88.1% | 12 | 12 | +64.3% | 12 |
| latest print Q1 FY20 (2019-09-19 to 2019-12-13) | 13 | +55.7% | +48.7% to +71.0% | 13 | 10 | +72.7% | 13 |
| latest print Q2 FY20 (2019-12-19 to 2019-12-27) | 2 | +74.0% | +71.6% to +74.0% | 2 | 2 | +81.5% | 2 |

3y (52 dates with one): 5 of 52 cleared, 9 beat SPY; range +3.4% to +66.0%
1-year total returns: -41.1% to +91.1%. 2-year return less SPY: -7.2 to +50.7 points.
Deepest fall inside the two years: -54.3% to -45.1%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2020-01-03 to 2020-01-24) | 2 | +72.4% | +63.1% to +72.4% | 2 | 2 | +73.9% | 0 |
| class RICH, legacy tier BUY (2020-01-10 to 2020-02-21) | 5 | +60.1% | +39.5% to +67.3% | 5 | 5 | +67.9% | 0 |
| class CHEAP, legacy tier BUY (2020-01-31 to 2020-06-26) | 19 | +72.9% | +57.7% to +107.7% | 19 | 19 | +108.2% | 19 |
| class RICH, legacy tier AVOID (2020-07-02 to 2020-12-31) | 27 | -31.9% | -43.6% to +49.2% | 5 | 6 | -11.9% | 21 |
| FY20E $10.9 (2020-01-03 to 2020-03-13) | 11 | +63.6% | +39.5% to +105.2% | 11 | 11 | +73.1% | 4 |
| FY20E $15.5 (2020-03-19 to 2020-06-26) | 15 | +72.9% | +57.7% to +107.7% | 15 | 15 | +109.6% | 15 |
| FY21E $9.5 (2020-07-02 to 2020-12-31) | 27 | -31.9% | -43.6% to +49.2% | 5 | 6 | -11.9% | 21 |
| latest print Q2 FY20 (2020-01-03 to 2020-03-13) | 11 | +63.6% | +39.5% to +105.2% | 11 | 11 | +73.1% | 4 |
| latest print Q3 FY20 (2020-03-19 to 2020-06-26) | 15 | +72.9% | +57.7% to +107.7% | 15 | 15 | +109.6% | 15 |
| latest print Q4 FY20 (2020-07-02 to 2020-09-11) | 11 | +31.3% | -7.4% to +49.2% | 5 | 6 | +27.3% | 5 |
| latest print Q1 FY21 (2020-09-17 to 2020-12-11) | 13 | -37.7% | -43.6% to -31.3% | 0 | 0 | -21.7% | 13 |
| latest print Q2 FY21 (2020-12-18 to 2020-12-31) | 3 | -31.9% | -35.1% to -30.6% | 0 | 0 | -22.7% | 3 |

3y (53 dates with one): 22 of 53 cleared, 30 beat SPY; range -12.1% to +118.9%
1-year total returns: -18.3% to +190.2%. 2-year return less SPY: -58.4 to +57.8 points.
Deepest fall inside the two years: -54.7% to -32.0%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-03-12) | 10 | -17.3% | -23.7% to -13.0% | 0 | 0 | -21.4% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2021-03-19 to 2021-12-31) | 6 | +1.3% | -18.5% to +14.2% | 0 | 2 | -8.5% | 2 |
| class CHEAP, legacy tier WATCHLIST (2021-03-26 to 2021-06-18) | 6 | -16.7% | -20.0% to -15.1% | 0 | 0 | -30.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2021-05-07 to 2021-06-11) | 6 | -24.1% | -26.4% to -21.4% | 0 | 0 | -35.0% | 0 |
| class CHEAP, legacy tier BUY (2021-06-25 to 2021-12-17) | 24 | +1.7% | -17.6% to +22.9% | 0 | 12 | -17.6% | 12 |
| FY21E $9.5 (2021-01-08 to 2021-03-12) | 10 | -17.3% | -23.7% to -13.0% | 0 | 0 | -21.4% | 10 |
| FY21E $17.9 (2021-03-19 to 2021-06-18) | 14 | -18.9% | -26.4% to -14.3% | 0 | 0 | -30.8% | 0 |
| FY22E $21 (2021-06-25 to 2021-12-31) | 16 | -0.4% | -17.6% to +16.0% | 0 | 2 | -22.6% | 2 |
| FY22E $20.4 (2021-09-23 to 2021-12-10) | 12 | +11.8% | +0.3% to +22.9% | 0 | 12 | -5.4% | 12 |
| latest print Q2 FY21 (2021-01-08 to 2021-03-12) | 10 | -17.3% | -23.7% to -13.0% | 0 | 0 | -21.4% | 10 |
| latest print Q3 FY21 (2021-03-19 to 2021-06-18) | 14 | -18.9% | -26.4% to -14.3% | 0 | 0 | -30.8% | 0 |
| latest print Q4 FY21 (2021-06-25 to 2021-09-17) | 13 | -1.2% | -17.6% to +2.9% | 0 | 1 | -25.7% | 1 |
| latest print Q1 FY22 (2021-09-23 to 2021-12-10) | 12 | +11.8% | +0.3% to +22.9% | 0 | 12 | -5.4% | 12 |
| latest print Q2 FY22 (2021-12-17 to 2021-12-31) | 3 | +1.3% | +1.3% to +16.0% | 0 | 1 | -7.3% | 1 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -17.2% to +33.1%
1-year total returns: -35.4% to +9.0%. 2-year return less SPY: -31.8 to +21.6 points.
Deepest fall inside the two years: -54.7% to -46.1%.

## What the 2018-2021 labels suggest (hypotheses only)

- **The call held on 135 of 209 dates: CHEAP 91 of 135, FAIR 0 of 19, RICH 44 of 55.** By year: 19 of 52, 52 of 52, 40 of 53, 24 of 52.
- **CHEAP was early in 2018, then right for eighteen months.** The 26 CHEAP dates from 2018-06-21 to 2018-12-14 ($184 to $255) returned -42% to +58%, median -2%: the range they rested on fell from $17.50 to $16.05 in
  December 2018 and to $12.00 the next September. From 2018-12-20 to 2019-12-27 ($143 to $198) all 54 cleared the hurdle (+36% to +107%).
- **The pandemic decided most of these returns, not the model.** The dates of 2019 and early 2020 end their two years in the delivery boom of 2020-2021; no filing of their day foresaw it. Read their hit rate as one event, not
  as 54 confirmations.
- **The suspension did no harm.** The 15 dates from 2020-03-19 to 2020-06-26, on fiscal 2019's $15.52, all returned +58% or more. The class was the same on the suspended range.
- **RICH missed the first four months of the recovery.** The ten RICH dates that cleared the hurdle are five in January and February 2020 and five from July 2020, when $9.50 still stood for the year. From 2020-09-17 to
  2021-03-12 all 26 RICH dates held (-44% to -13%).
- **The first range after the pandemic turned the call the wrong way.** On 2021-03-19 the $17.60-18.20 made the stock CHEAP at $280. None of the 14 dates to 2021-06-18 held (-26% to -14%).
- **Distance to the panic floor ordered the dates for the fourth range running.** At or under it 63 of 72 dates cleared the hurdle (median +66%); up to 20% above, 20 of 64 (+3%); 20 to 40% above, 2 of 23 (-32%);
  further above, 3 of 50 (-31%). Rank correlation with the two-year return -0.81, and -0.74 with the return over SPY.
- **The adjusted gap ordered them weakly** (0.29), and the proxy composite pointed the wrong way again, this time strongly (-0.62): good quarters came at high prices.

**What could be used from this, once tested elsewhere:** weigh the distance to the panic floor above the class, as in the three earlier ranges; treat a strong proxy composite in a cyclical as a warning rather than a comfort; and
distrust a CHEAP that rests on the first fiscal-year range after a boom. The windows overlap, so these four years hold perhaps three to five independent observations of one stock, with one pandemic across most of them.
It is not evidence for a rule, and nothing here goes back into the method.
