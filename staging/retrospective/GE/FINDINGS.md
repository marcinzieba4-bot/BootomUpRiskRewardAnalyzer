# GE retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GE weekly dates from 2008-01-04 to 2009-12-31 (General Electric Company, NYSE: GE). They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (last of them 60aebe3b6), on 2026-12-25.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The
15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/ge/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -40.0% | -52.0% to +24.4% | 0 | 0 | -44.3% | 0 |
| FY07E $2.21 (2008-01-04 to 2008-01-11) | 2 | -47.1% | -52.0% to -47.1% | 0 | 0 | -62.1% | 0 |
| FY08E $2.2 (2008-01-18 to 2008-04-04) | 12 | -46.7% | -49.9% to -44.2% | 0 | 0 | -60.2% | 0 |
| FY08E $2.25 (2008-04-11 to 2008-09-19) | 24 | -40.0% | -43.6% to -34.1% | 0 | 0 | -44.3% | 0 |
| FY08E $2.02 (2008-09-26 to 2008-12-26) | 14 | -0.8% | -29.1% to +24.4% | 0 | 0 | -8.3% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -47.1% | -52.0% to -47.1% | 0 | 0 | -62.1% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-04) | 12 | -46.7% | -49.9% to -44.2% | 0 | 0 | -60.2% | 0 |
| latest print Q1 2008 (2008-04-11 to 2008-07-03) | 13 | -40.0% | -43.1% to -36.5% | 0 | 0 | -49.4% | 0 |
| latest print Q2 2008 (2008-07-11 to 2008-10-03) | 13 | -39.7% | -43.6% to -18.4% | 0 | 0 | -42.5% | 0 |
| latest print Q3 2008 (2008-10-10 to 2008-12-26) | 12 | +1.0% | -14.6% to +24.4% | 0 | 0 | -4.7% | 0 |

3 years: none of 52 cleared the hurdle or beat SPY; range -42.9% to +24.7%. 1-year total returns: -74.2% to +17.0%. 2-year return less SPY: -51.4 to -22.7 points. Deepest fall inside the two years: -82.7% to -61.0%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +42.5% | -1.5% to +201.3% | 29 | 31 | +31.0% | 33 |
| FY08E $2.02 (2009-01-02 to 2009-01-16) | 3 | +21.9% | +13.4% to +42.5% | 1 | 0 | +3.6% | 1 |
| FY09E $1.78 (2009-01-23 to 2009-12-31) | 50 | +45.6% | -1.5% to +201.3% | 28 | 31 | +31.8% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +21.9% | +13.4% to +42.5% | 1 | 0 | +3.6% | 1 |
| latest print Q4 2008 (2009-01-23 to 2009-04-09) | 12 | +95.8% | +73.0% to +201.3% | 12 | 12 | +60.8% | 12 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +61.0% | +42.3% to +85.0% | 13 | 12 | +37.6% | 13 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +17.1% | -1.0% to +66.2% | 3 | 4 | +28.4% | 4 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +13.4% | -1.5% to +28.0% | 0 | 3 | +16.8% | 3 |

3 years: 35 of 53 cleared the hurdle, 47 beat SPY; range +14.8% to +182.7%. 1-year total returns: -7.8% to +137.3%. 2-year return less SPY: -26.6 to +102.6 points. Deepest fall inside the two years: -61.0% to -28.8%.

Two-year price nearest to: BEAR on 103 dates, BASE on 2 (both years).

## What the labels suggest (hypotheses only)

- **The model said CHEAP and BUY 105 times and the call held 33 times: 0 of 52 in 2008, 33 of 53 in 2009.** A label that never changes cannot rank anything, so what follows is about the numbers under it.
- **Before the crash the call failed completely.** On the 38 dates to 2008-09-19 the two-year return was -52% to -34%, about 30 points behind SPY. The stock was not cheap against what it would earn: the guide of $2.20-2.30
  became $1.78, then about $1.
- **Full agreement was no protection.** All eight robustness variants said CHEAP on every date, and no reading of a guide, dividend or vintage changed that (README). They move one input at a time and share the same earnings figure and the same ten-year multiple.
- **The multiple's own history misled.** A median of 21-22x came from 1998-2001. The two-year price landed nearest to BEAR on 103 of 105 dates.
- **The distance to the EPP floor separated good dates from bad ones.** At 60% or more under the floor (17 dates, from 2008-11-21) 16 cleared the hurdle, median +92%. From 45% to 60% under it 13 of 47 did, median +15%.
  Less than 45% under it none of 41 did, and all 41 lost money. The rank correlation with the two-year return is -0.95, and -0.70 on the return less SPY. Price alone gives -0.97 and -0.85, so the gap adds nothing to price here.
- **The signals did not time it.** The proxy composite ran against the return (-0.66; -0.79 against SPY): it was highest early in 2008 (2.75) and low through the recovery (1.35, then 1.15 from July 2009).
- **What worked was January to July 2009:** all 26 dates from 2009-01-23 to 07-17 cleared the hurdle and 25 beat SPY, median +74%. By then the capital had been raised and the funding guaranteed; the buyer still sat through falls
  of 29-51%.
- **From August 2009 the call was a coin toss at best:** 2 of 24 dates cleared the hurdle and 6 beat SPY. These are mostly the dates that turn RICH on the last four quarters' EPS or on a three-year window (README).

**What could be used from this, once tested elsewhere:** when a company earns a large part of its profit from lending, do not act on CHEAP while its own guide is being cut or withdrawn; wait until the funding question is
settled. Treat a BUY that rests on a multiple from another era, or on last year's EPS when the last four quarters are far below it, as unproven. Size a deep-value entry for a further fall of a third to a half.

**Limits.** One company, one crash and one recovery. Weekly dates share almost all of their two-year windows, so the 105 rows are a handful of independent observations.

# 2010-2013 (hindsight)

The 209 dates from 2010-01-08 to 2013-12-31, scored only after their build, validation outputs, README section and firewall result were committed and pushed (last of them 93fb5569f7), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/ge/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-01-15) | 2 | +21.1% | +18.8% to +21.1% | 0 | 2 | +10.3% | 2 |
| class RICH, legacy tier WATCHLIST (2010-01-22 to 2010-03-05) | 7 | +25.9% | +22.3% to +28.3% | 0 | 1 | +12.6% | 6 |
| class RICH, legacy tier AVOID (2010-03-12 to 2010-12-31) | 31 | +30.7% | +5.6% to +47.5% | 13 | 19 | +11.7% | 12 |
| class CHEAP, legacy tier WATCHLIST (2010-06-04 to 2010-11-26) | 11 | +42.5% | +22.8% to +50.3% | 9 | 10 | +19.8% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2010-07-02 to 2010-07-02) | 1 | +56.7% | +56.7% to +56.7% | 1 | 1 | +28.9% | 1 |
| FY09E $1.78 (2010-01-08 to 2010-01-15) | 2 | +21.1% | +18.8% to +21.1% | 0 | 2 | +10.3% | 2 |
| FY10E $1.03 (2010-01-22 to 2010-12-31) | 50 | +31.3% | +5.6% to +56.7% | 23 | 31 | +13.3% | 29 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +21.1% | +18.8% to +21.1% | 0 | 2 | +10.3% | 2 |
| latest print Q4 2009 (2010-01-22 to 2010-04-09) | 12 | +25.0% | +9.8% to +28.3% | 0 | 1 | +11.3% | 11 |
| latest print Q1 2010 (2010-04-16 to 2010-07-09) | 13 | +23.4% | +5.6% to +56.7% | 3 | 5 | +8.9% | 11 |
| latest print Q2 2010 (2010-07-16 to 2010-10-08) | 13 | +42.4% | +35.2% to +50.3% | 13 | 13 | +15.9% | 6 |
| latest print Q3 2010 (2010-10-15 to 2010-12-31) | 12 | +35.8% | +19.2% to +47.0% | 7 | 12 | +18.7% | 1 |

3 years: 37 of 52 cleared the hurdle, 41 beat SPY; range +22.8% to +82.6%. 1-year total returns: -6.1% to +42.3%. 2-year return less SPY: -13.3 to +20.0 points. Deepest fall inside the two years: -31.7% to -31.7%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 23 | +20.9% | +11.7% to +64.3% | 4 | 9 | +5.9% | 14 |
| class FAIR, legacy tier WATCHLIST (2011-05-20 to 2011-07-15) | 7 | +30.5% | +27.3% to +36.3% | 3 | 6 | +15.4% | 7 |
| class CHEAP, legacy tier WATCHLIST (2011-06-10 to 2011-12-16) | 17 | +62.0% | +35.7% to +83.5% | 17 | 17 | +40.4% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-19 to 2011-11-25) | 5 | +67.7% | +64.6% to +92.0% | 5 | 5 | +49.8% | 5 |
| FY10E $1.03 (2011-01-07 to 2011-01-14) | 2 | +22.1% | +19.5% to +22.1% | 0 | 2 | +10.0% | 0 |
| FY11E $1.15 (2011-01-21 to 2011-12-30) | 50 | +37.5% | +11.7% to +92.0% | 29 | 35 | +20.4% | 43 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +22.1% | +19.5% to +22.1% | 0 | 2 | +10.0% | 0 |
| latest print Q4 2010 (2011-01-21 to 2011-04-15) | 13 | +20.4% | +11.7% to +28.1% | 0 | 3 | +2.6% | 10 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +29.1% | +15.8% to +37.5% | 5 | 8 | +14.8% | 13 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +61.3% | +38.2% to +69.5% | 13 | 13 | +43.7% | 11 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +70.3% | +58.8% to +92.0% | 11 | 11 | +40.4% | 9 |

3 years: 30 of 52 cleared the hurdle, 18 beat SPY; range +29.3% to +98.9%. 1-year total returns: -8.6% to +54.0%. 2-year return less SPY: -6.6 to +31.4 points. Deepest fall inside the two years: -31.7% to -13.5%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +36.9% | +15.3% to +54.5% | 36 | 15 | +26.9% | 16 |
| FY11E $1.15 (2012-01-06 to 2012-01-13) | 2 | +54.5% | +50.1% to +54.5% | 2 | 2 | +29.1% | 0 |
| FY12E $1.23 (2012-01-20 to 2012-12-28) | 50 | +36.5% | +15.3% to +53.1% | 34 | 13 | +26.5% | 16 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +54.5% | +50.1% to +54.5% | 2 | 2 | +29.1% | 0 |
| latest print Q4 2011 (2012-01-20 to 2012-04-13) | 13 | +40.9% | +32.2% to +46.9% | 13 | 9 | +27.6% | 0 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +45.4% | +34.5% to +53.1% | 13 | 4 | +29.8% | 0 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +28.5% | +15.3% to +41.2% | 3 | 0 | +22.5% | 10 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +30.7% | +20.1% to +39.5% | 5 | 0 | +24.0% | 6 |

3 years: 16 of 52 cleared the hurdle, 5 beat SPY; range +18.3% to +63.9%. 1-year total returns: +7.3% to +40.0%. 2-year return less SPY: -23.6 to +6.6 points. Deepest fall inside the two years: -14.6% to -13.4%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +17.3% | +10.8% to +33.2% | 1 | 6 | +9.8% | 46 |
| FY12E $1.23 (2013-01-04 to 2013-01-11) | 2 | +26.1% | +21.7% to +26.1% | 0 | 0 | +22.7% | 2 |
| FY13E $1.39 (2013-01-18 to 2013-12-31) | 51 | +17.3% | +10.8% to +33.2% | 1 | 6 | +9.0% | 44 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +26.1% | +21.7% to +26.1% | 0 | 0 | +22.7% | 2 |
| latest print Q4 2012 (2013-01-18 to 2013-04-12) | 13 | +15.2% | +13.0% to +28.9% | 0 | 0 | +11.2% | 13 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +24.3% | +18.0% to +33.2% | 1 | 0 | +10.9% | 12 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +12.8% | +10.8% to +22.4% | 0 | 0 | +7.3% | 13 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +19.4% | +15.7% to +21.0% | 0 | 6 | -1.9% | 6 |

3 years: 2 of 53 cleared the hurdle, 39 beat SPY; range +18.8% to +57.1%. 1-year total returns: -5.6% to +33.3%. 2-year return less SPY: -28.7 to +2.7 points. Deepest fall inside the two years: -18.4% to -14.6%.

Two-year price nearest to: BASE on 68 dates, BULL on 141 (all four years).

## What the labels of 2010-2013 suggest (hypotheses only)

- **CHEAP worked, and it was rare:** 32 of 36 dates cleared the hurdle, 35 beat SPY, median +56% (13 points ahead). Apart from two in January 2010 they fall in June to November 2010 and June to December 2011, after falls in the price. FAIR: 7 dates, 3 cleared, median +31%.
- **RICH was right less than it looks.** 54 of 166 dates cleared the hurdle and 50 beat SPY, median +24% (5 points behind). The call held on 94.
- **Its worst stretch was 2011-12-23 to 2012-07-13:** all 30 dates cleared the hurdle, median +43%, and the call held on none. BASE was then -0.7% to -8.8% a year, in part because reported revenues still compared with quarters that held NBC Universal.
  17 dates of 2011-2012 change class on the releases' own growth without it, all toward CHEAP (README).
- **From 2012-07-20 RICH held:** 62 of 77 dates, median +21%, 13 points behind SPY. The stock still rose; the market rose more.
- **The distance to the EPP floor ranked the dates again:** rank correlation -0.72 with the two-year return and -0.74 with the return less SPY. More than 10% under the floor: 19 of 21 cleared and all beat SPY, median +64%. Up to 10% above it:
  37 of 65 cleared. More than that: 7 of 85, 11 points behind SPY. Price alone gives -0.65 and -0.73, the P/E -0.77 and -0.60.
- **The signals did not rank anything** (-0.13), as in 2008-2009.
- **The robustness block did not help RICH.** The 91 dates on which all eight variants said RICH had a median of +24%, the 75 split ones +26%; but the unanimous ones trailed SPY by 10 points and the split ones by none.
- **2010-01-08 and 01-15 still said BUY on 2008's EPS.** They returned +19% and +21%: no loss, no hurdle.

**What could be used from this, once tested elsewhere:** buy such a company when it trades under the EPP floor and the funding question is settled, as in 2010-2011 and not in 2008. Judge growth without a business just sold before calling a stock RICH. A
price more than 10% above the floor was a reason to prefer the index, not to expect a loss.

**Limits.** One company in one recovery and a rising market: no date lost money over two years. The two-year windows overlap almost entirely, so the 36 CHEAP dates are about two independent episodes.

# 2014-2017 (hindsight)

The 208 dates from 2014-01-10 to 2017-12-29, scored only after their build, validation outputs, README section and firewall result were committed and pushed (last of them 03a9074d5b), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/ge/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +23.0% | +12.2% to +35.4% | 1 | 51 | +9.8% | 0 |
| FY13E $1.39 (2014-01-10 to 2014-01-10) | 1 | +12.2% | +12.2% to +12.2% | 0 | 1 | -0.2% | 0 |
| FY14E $1.47 (2014-01-17 to 2014-12-26) | 50 | +23.7% | +14.0% to +35.4% | 1 | 50 | +10.1% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-10) | 1 | +12.2% | +12.2% to +12.2% | 0 | 1 | -0.2% | 0 |
| latest print Q4 2013 (2014-01-17 to 2014-04-11) | 13 | +22.9% | +14.0% to +29.6% | 0 | 13 | +8.1% | 0 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +19.9% | +17.0% to +28.2% | 0 | 13 | +6.4% | 0 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +26.9% | +18.9% to +31.3% | 0 | 13 | +14.4% | 0 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +23.7% | +17.9% to +35.4% | 1 | 11 | +17.2% | 0 |

3 years: none of 51 cleared the hurdle or beat SPY; range -23.6% to +32.5%. 1-year total returns: -7.9% to +25.3%. 2-year return less SPY: +3.6 to +18.5 points. Deepest fall inside the two years: -18.4% to -18.4%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +8.3% | -38.3% to +40.8% | 4 | 15 | +12.2% | 38 |
| FY14E $1.47 (2015-01-02 to 2015-01-16) | 3 | +38.6% | +33.5% to +40.8% | 3 | 3 | +26.4% | 0 |
| FY15E $1.51 (2015-01-23 to 2015-05-08) | 16 | +25.9% | +11.8% to +33.2% | 1 | 12 | +21.3% | 4 |
| FY15E $1.41 (2015-05-15 to 2015-08-07) | 13 | +7.8% | +5.0% to +12.6% | 0 | 0 | +11.2% | 13 |
| FY15E $1.24 (2015-08-14 to 2015-12-31) | 21 | -18.0% | -38.3% to +12.5% | 0 | 0 | -2.9% | 21 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +38.6% | +33.5% to +40.8% | 3 | 3 | +26.4% | 0 |
| latest print Q4 2014 (2015-01-23 to 2015-04-10) | 12 | +26.8% | +11.8% to +33.2% | 1 | 11 | +22.2% | 1 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | +10.2% | +6.2% to +17.2% | 0 | 1 | +11.2% | 12 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +5.3% | -9.8% to +12.5% | 0 | 0 | +15.0% | 13 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | -34.1% | -38.3% to -12.9% | 0 | 0 | -10.2% | 12 |

3 years: none of 53 cleared the hurdle or beat SPY; range -70.6% to -11.4%. 1-year total returns: -1.9% to +34.2%. 2-year return less SPY: -74.7 to +23.8 points. Deepest fall inside the two years: -47.3% to -16.1%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | -52.2% | -73.8% to -27.9% | 0 | 0 | -40.8% | 52 |
| FY15E $1.24 (2016-01-08 to 2016-01-15) | 2 | -27.9% | -29.5% to -27.9% | 0 | 0 | -9.6% | 2 |
| FY16E $0.94 (2016-01-22 to 2016-12-30) | 50 | -52.2% | -73.8% to -36.5% | 0 | 0 | -42.8% | 50 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | -27.9% | -29.5% to -27.9% | 0 | 0 | -9.6% | 2 |
| latest print Q4 2015 (2016-01-22 to 2016-04-15) | 13 | -45.3% | -52.7% to -36.5% | 0 | 0 | -22.6% | 13 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | -47.8% | -53.0% to -43.7% | 0 | 0 | -33.9% | 13 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | -53.7% | -57.0% to -49.7% | 0 | 0 | -46.0% | 13 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | -71.3% | -73.8% to -51.7% | 0 | 0 | -55.8% | 11 |

3 years: none of 52 cleared the hurdle or beat SPY; range -67.7% to -54.8%. 1-year total returns: -42.8% to +14.4%. 2-year return less SPY: -101.4 to -77.1 points. Deepest fall inside the two years: -79.2% to -47.3%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-10-13) | 41 | -61.3% | -70.1% to -54.2% | 0 | 0 | -60.3% | 41 |
| class FAIR, legacy tier WATCHLIST (2017-10-20 to 2017-10-20) | 1 | -58.7% | -58.7% to -58.7% | 0 | 0 | -59.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2017-10-27 to 2017-11-10) | 3 | -43.8% | -52.5% to -39.0% | 0 | 0 | -53.1% | 0 |
| class CHEAP, legacy tier BUY (2017-11-17 to 2017-12-29) | 7 | -31.3% | -31.9% to -30.9% | 0 | 0 | -44.1% | 0 |
| FY16E $0.94 (2017-01-06 to 2017-01-13) | 2 | -67.6% | -70.1% to -67.6% | 0 | 0 | -59.6% | 2 |
| FY17E $1 (2017-01-20 to 2017-12-29) | 50 | -59.3% | -66.4% to -30.9% | 0 | 0 | -59.7% | 39 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | -67.6% | -70.1% to -67.6% | 0 | 0 | -59.6% | 2 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | -62.8% | -66.4% to -61.3% | 0 | 0 | -60.8% | 13 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | -59.3% | -63.8% to -55.4% | 0 | 0 | -61.1% | 13 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | -58.8% | -63.1% to -54.2% | 0 | 0 | -59.3% | 13 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | -31.5% | -58.7% to -30.9% | 0 | 0 | -46.3% | 0 |

3 years: none of 52 cleared the hurdle or beat SPY; range -74.4% to -32.0%. 1-year total returns: -57.7% to -37.5%. 2-year return less SPY: -94.2 to -53.4 points. Deepest fall inside the two years: -78.8% to -64.7%.

Two-year price nearest to: BULL on 84 dates, BASE on 48, BEAR on 76 (all four years).

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH was the call on 197 of 208 dates and held on 131, but not evenly.** To 2015-04-10 it failed on 65 of 66 dates: the stock returned a median +25% over two years, 11 points ahead of SPY. From 2015-04-17 it held on 130 of 131.
- **The turn came with the plan to leave GE Capital.** The last date to beat SPY is 2015-04-24, two weeks after the announcement. On the 17 dates to 2015-08-07 the median was +9%, 11 points behind; on the 23 to 2016-01-15 it was -23%, 51 points behind.
- **The dates from 2016-01-22 to 2017-10-13 were the worst of the ten years scored so far:** all 91 lost money, -74% to -37%, median -57%. The model said RICH on all of them, at 23 to 35 times earnings.
- **CHEAP and BUY failed on all 7 dates** (2017-11-17 to 12-29): median -31%, 56 points behind SPY. FAIR failed on its 4. They rest on last year's $1.00, on a multiple range lifted by restated years, and on growth that was bought (README). This repeats 2008:
  a BUY after a fast fall, on an EPS figure already out of date.
- **Not using the 2017 target was right here.** At $1.65, 37 dates from March to November 2017 would have turned to CHEAP or FAIR; those dates returned a median -59%. One outcome does not prove the rule: it was kept because of the basis, not the result.
- **The multiple ranked the dates best:** rank correlation of the P/E with the two-year return -0.86, and -0.91 with the return less SPY. The distance to the EPP floor gives -0.56 and -0.71, price alone -0.55 and -0.65. All 79 dates more than 45% above the
  floor lost money. Closer to the floor the distance did not help: at 20% or less, 14 of 25 lost money.
- **The signals did not rank anything** (-0.19), for the third range in a row.

**What could be used from this, once tested elsewhere:** when a company sells the businesses that earned much of its profit, watch the multiple on what is left. A price that stands still while the remaining earnings fall by a third is a rise in the
multiple, and here it preceded the losses. Do not act on a CHEAP call made within weeks of a price break while the latest quarters run below last year's EPS and the company has stopped repeating its target. A guide on the company's own measure, two thirds above
reported EPS, is a warning to check what it leaves out.

**Limits.** One company, one long decline. The two-year windows overlap almost entirely, so 208 rows are three or four independent episodes. The two-year returns to 2019 include the spin-off of February 2019 through Yahoo's price adjustment.

# 2018-2021 (hindsight)

The 209 dates from 2018-01-05 to 2021-12-31, scored only after their build, validation outputs, README section and firewall result were committed and pushed (last of them be02e39693), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/ge/findings_tables.py 2018,2019,2020,2021`. Prices before 2021-08-02 are on the shares before the 1-for-8 reverse split.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2018-01-05 to 2018-12-28) | 43 | -43.3% | -53.8% to +62.3% | 6 | 4 | -27.3% | 6 |
| class CHEAP, legacy tier WATCHLIST (2018-01-25 to 2018-01-25) | 1 | -22.2% | -22.2% to -22.2% | 0 | 0 | -35.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-02 to 2018-05-18) | 8 | -14.6% | -54.4% to -7.9% | 0 | 0 | -28.6% | 0 |
| FY17E $1 (2018-01-05 to 2018-01-19) | 3 | -30.6% | -33.1% to -21.9% | 0 | 0 | -44.9% | 0 |
| FY18E $1 (2018-01-25 to 2018-04-13) | 12 | -22.2% | -49.5% to -7.9% | 0 | 0 | -25.8% | 0 |
| FY18E $0.85 (2018-04-20 to 2018-12-28) | 37 | -44.1% | -54.4% to +62.3% | 6 | 4 | -27.5% | 6 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -30.6% | -33.1% to -21.9% | 0 | 0 | -44.9% | 0 |
| latest print Q4 2017 (2018-01-25 to 2018-04-13) | 12 | -22.2% | -49.5% to -7.9% | 0 | 0 | -25.8% | 0 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | -48.4% | -54.4% to -34.7% | 0 | 0 | -29.0% | 0 |
| latest print Q2 2018 (2018-07-20 to 2018-10-26) | 15 | -44.2% | -50.2% to -31.3% | 0 | 0 | -27.6% | 0 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +42.3% | -22.8% to +62.3% | 6 | 4 | +13.9% | 6 |

3 years: 8 of 52 cleared the hurdle, 0 beat SPY; range -37.1% to +82.7%. 1-year total returns: -53.6% to +66.7%. 2-year return less SPY: -73.4 to +18.0 points. Deepest fall inside the two years: -64.7% to -56.1%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +32.4% | +2.7% to +60.3% | 28 | 4 | +1.3% | 28 |
| FY18E $0.85 (2019-01-04 to 2019-01-25) | 4 | +33.3% | +25.7% to +34.1% | 2 | 0 | -4.7% | 2 |
| FY19E $0.85 (2019-02-01 to 2019-12-27) | 48 | +32.4% | +2.7% to +60.3% | 26 | 4 | +2.6% | 26 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +33.3% | +25.7% to +34.1% | 2 | 0 | -4.7% | 2 |
| latest print Q4 2018 (2019-02-01 to 2019-04-26) | 13 | +32.4% | +10.4% to +51.9% | 7 | 2 | -14.6% | 7 |
| latest print Q1 2019 (2019-05-01 to 2019-07-26) | 13 | +30.7% | +20.3% to +49.8% | 6 | 0 | -2.1% | 6 |
| latest print Q2 2019 (2019-08-01 to 2019-10-25) | 13 | +47.1% | +29.3% to +60.3% | 12 | 2 | +30.9% | 12 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | +9.8% | +2.7% to +32.2% | 1 | 0 | +12.5% | 1 |

3 years: 1 of 52 cleared the hurdle, 0 beat SPY; range -25.0% to +58.5%. 1-year total returns: -44.7% to +51.8%. 2-year return less SPY: -47.2 to +6.1 points. Deepest fall inside the two years: -58.3% to -58.3%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-11-20) | 47 | +25.4% | -8.9% to +84.5% | 21 | 22 | +67.4% | 28 |
| class CHEAP, legacy tier ACCUMULATE (2020-11-27 to 2020-11-27) | 1 | +6.7% | +6.7% to +6.7% | 0 | 0 | -1.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-12-04 to 2020-12-11) | 2 | +0.6% | -8.1% to +0.6% | 0 | 0 | -6.3% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-12-18 to 2020-12-31) | 3 | -3.3% | -9.5% to -2.3% | 0 | 0 | -6.2% | 2 |
| FY19E $0.85 (2020-01-03 to 2020-01-24) | 4 | +7.2% | +1.2% to +9.9% | 0 | 0 | +9.6% | 0 |
| FY20E $0.85 (2020-01-30 to 2020-02-21) | 4 | -4.8% | -8.9% to -2.0% | 0 | 0 | +0.9% | 0 |
| FY20E $0.74 (2020-02-28 to 2020-12-31) | 45 | +26.3% | -9.5% to +84.5% | 21 | 22 | +67.9% | 32 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +7.2% | +1.2% to +9.9% | 0 | 0 | +9.6% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +48.0% | -8.9% to +84.5% | 7 | 2 | +63.0% | 7 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +25.4% | +12.3% to +72.3% | 5 | 4 | +74.9% | 5 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +42.3% | +17.0% to +56.9% | 8 | 13 | +69.6% | 13 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +6.7% | -9.5% to +33.9% | 1 | 3 | -1.7% | 7 |

3 years: 43 of 53 cleared the hurdle, 44 beat SPY; range -10.3% to +209.6%. 1-year total returns: -15.8% to +142.3%. 2-year return less SPY: -50.5 to +31.7 points. Deepest fall inside the two years: -58.3% to -29.7%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2021-01-08 to 2021-01-22) | 3 | +12.7% | +2.3% to +14.1% | 0 | 2 | -11.3% | 1 |
| class CHEAP, legacy tier BUY (2021-01-27 to 2021-12-31) | 49 | +32.2% | +2.2% to +73.8% | 25 | 47 | -2.6% | 47 |
| FY20E $0.74 (2021-01-08 to 2021-01-22) | 3 | +12.7% | +2.3% to +14.1% | 0 | 2 | -11.3% | 1 |
| FY21E $0.74 (2021-01-27 to 2021-07-28) | 27 | +18.2% | +2.2% to +41.4% | 6 | 25 | -16.7% | 25 |
| FY21E $5.92 (2021-08-06 to 2021-12-31) | 22 | +40.6% | +29.0% to +73.8% | 19 | 22 | +13.1% | 22 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +12.7% | +2.3% to +14.1% | 0 | 2 | -11.3% | 1 |
| latest print Q4 2020 (2021-01-27 to 2021-04-23) | 13 | +13.3% | +2.2% to +18.2% | 0 | 11 | -20.2% | 11 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +26.8% | +17.6% to +41.4% | 5 | 13 | -15.4% | 13 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | +39.2% | +31.3% to +47.9% | 12 | 13 | +8.2% | 13 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | +60.1% | +29.0% to +73.8% | 8 | 10 | +32.3% | 10 |

3 years: 52 of 52 cleared the hurdle, 52 beat SPY; range +82.3% to +215.0%. 1-year total returns: -41.2% to +14.2%. 2-year return less SPY: -6.3 to +71.0 points. Deepest fall inside the two years: -46.8% to -40.8%.

Two-year price nearest to: BEAR on 136 dates, BASE on 73 (all four years).

## What the labels of 2018-2021 suggest (hypotheses only)

- **CHEAP was the call on 201 of 209 dates and held on 109.** It says little about when: it was right or wrong with the period, not with the model.

  | Dates | Dates scored | Median 2-yr total return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | 2018-01-05 to 2018-10-31 | 44 | -44% | 0 | 0 | 0 |
  | 2018-11-09 to 2019-01-25 | 12 | +37% | 8 | 4 | 8 |
  | 2019-02-01 to 2019-10-31 | 40 | +34% | 26 | 4 | 26 |
  | 2019-11-08 to 2020-02-28 | 17 | +7% | 0 | 0 | 0 |
  | 2020-03-06 to 2020-10-29 | 35 | +42% | 21 | 20 | 26 |
  | 2020-11-06 to 2021-01-27 | 13 | +7% | 0 | 5 | 8 |
  | 2021-02-05 to 2021-07-28 | 26 | +19% | 6 | 24 | 24 |
  | 2021-08-06 to 2021-12-31 | 22 | +41% | 19 | 22 | 22 |

- **The first 44 dates are the third long failure of CHEAP and BUY at GE,** after 2008 and late 2017. Each time the stock had fallen fast and the EPS in the multiple was already out of date.
- **The later gains came from the price paid, not from the class.** Below $9 the two-year return was positive on every date. The class was CHEAP at $18.76 and at $5.49 alike.
- **The distance to the EPP floor ranked the dates:** rank correlation with the two-year return -0.63 (-0.28 with the return less SPY). The third furthest below it (-66% to -41%) returned a median +43%, the middle third +13%, the third nearest to it (-26% to +4%) -9%.
- **Ratio B ranked them best** (-0.69, and -0.81 less SPY). Part of that is one break: BEAR rose on 2021-01-27, when old seams left the history, just before the best stretch against SPY.
- **The signals did not rank anything** (+0.16), for the fourth range in a row.
- **Leaving Adjusted EPS out cost nothing here.** With it, 56 CHEAP dates would have been RICH, 49 of them in 2021. Those returned a median +32%, 33 points ahead of SPY. This is luck as much as rule: the $0.74 of 2016 had nothing to do with why the stock rose.
- **RICH and FAIR (8 dates, 2020-12-04 to 2021-01-22):** median -1%, and the call held on 5.

**What could be used from this, once tested elsewhere:** for a company with several loss years, trust the distance to the floor more than the class, and only when it is extreme (here 40% or more below).
Count how many years have left the history before reading the class: with four of the last four gone, "cheap against its own range" compares the price with another company.

**Limits.** One company. The windows overlap almost entirely, so 209 rows are four or five episodes, and the pandemic low and the recovery of 2021-2023 decide most of them. The two-year returns include Wabtec (February 2019) and the spin-off of January 2023 through Yahoo's price adjustment.

# 2022-2026 (hindsight)

The 259 dates from 2022-01-07 to 2026-12-18, scored only after their build, validation outputs, README section and firewall result were committed and pushed (last of them d672478395), on 2026-12-25, with closes to 2026-12-24.
The 155 dates to 2024-12-20 have a two-year horizon; the 104 from 2024-12-27 on have none yet. The tables come from `retro/generators/ge/findings_tables.py 2022,2023,2024,2025,2026`. Returns include GE HealthCare (January 2023) and GE Vernova
(April 2024) at their first value, through Yahoo's price adjustment.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +242.3% | +60.3% to +391.9% | 52 | 52 | +170.1% | 52 |
| FY21E $5.92 (2022-01-07 to 2022-01-21) | 3 | +61.9% | +60.3% to +73.4% | 3 | 3 | +32.0% | 3 |
| FY22E $5.92 (2022-01-26 to 2022-12-30) | 49 | +242.4% | +77.4% to +391.9% | 49 | 49 | +170.7% | 49 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +61.9% | +60.3% to +73.4% | 3 | 3 | +32.0% | 3 |
| latest print Q4 2021 (2022-01-26 to 2022-04-22) | 13 | +131.9% | +77.4% to +180.7% | 13 | 13 | +59.5% | 13 |
| latest print Q1 2022 (2022-04-27 to 2022-07-22) | 13 | +268.5% | +234.6% to +316.6% | 13 | 13 | +149.9% | 13 |
| latest print Q2 2022 (2022-07-27 to 2022-10-21) | 13 | +289.0% | +236.9% to +391.9% | 13 | 13 | +184.5% | 13 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +239.9% | +224.6% to +283.4% | 10 | 10 | +200.3% | 10 |

3 years: 52 of 52 cleared the hurdle, 52 beat SPY; range +175.2% to +686.4%. 1-year total returns: -8.8% to +129.4%. 2-year return less SPY: +56.5 to +327.5 points. Deepest fall inside the two years: -40.8% to -11.6%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +200.8% | +125.5% to +260.2% | 52 | 52 | +139.5% | 52 |
| FY22E $5.92 (2023-01-06 to 2023-01-20) | 3 | +197.2% | +170.2% to +202.8% | 3 | 3 | +158.8% | 3 |
| FY23E $5.92 (2023-01-25 to 2023-12-29) | 49 | +200.8% | +125.5% to +260.2% | 49 | 49 | +136.5% | 49 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +197.2% | +170.2% to +202.8% | 3 | 3 | +158.8% | 3 |
| latest print Q4 2022 (2023-01-25 to 2023-04-21) | 13 | +190.6% | +125.5% to +218.4% | 13 | 13 | +140.5% | 13 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | +190.1% | +160.6% to +201.2% | 13 | 13 | +122.3% | 13 |
| latest print Q2 2023 (2023-07-26 to 2023-10-20) | 13 | +211.8% | +198.8% to +260.2% | 13 | 13 | +130.8% | 13 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | +213.5% | +197.4% to +257.6% | 10 | 10 | +146.6% | 10 |

3 years: 51 of the 51 dates with that horizon cleared the hurdle and beat SPY; range +226.4% to +475.4%. 1-year total returns: +61.2% to +128.6%. 2-year return less SPY: +98.6 to +197.4 points. Deepest fall inside the two years: -21.4% to -17.6%.

## 2024 (51 dates with a two-year horizon; 2024-12-27 has none yet)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | +105.2% | +58.9% to +224.3% | 51 | 51 | +85.8% | 51 |
| FY23E $5.92 (2024-01-05 to 2024-01-19) | 3 | +216.3% | +215.4% to +224.3% | 3 | 3 | +146.3% | 3 |
| FY24E $5.92 (2024-01-24 to 2024-12-20) | 48 | +104.3% | +58.9% to +187.3% | 48 | 48 | +84.6% | 48 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +216.3% | +215.4% to +224.3% | 3 | 3 | +146.3% | 3 |
| latest print Q4 2023 (2024-01-24 to 2024-04-19) | 13 | +143.0% | +81.8% to +187.3% | 13 | 13 | +102.7% | 13 |
| latest print Q1 2024 (2024-04-24 to 2024-07-19) | 13 | +104.3% | +76.3% to +136.9% | 13 | 13 | +81.2% | 13 |
| latest print Q2 2024 (2024-07-24 to 2024-10-18) | 13 | +97.9% | +62.9% to +126.5% | 13 | 13 | +81.0% | 13 |
| latest print Q3 2024 (2024-10-23 to 2024-12-20) | 9 | +79.6% | +58.9% to +110.4% | 9 | 9 | +80.8% | 9 |

No 3-year horizon yet. 1-year total returns: +7.7% to +90.8%. 2-year return less SPY: +24.9 to +174.3 points. Deepest fall inside the two years: -25.1% to -21.4%.

## 2024-12-27 to 2026-12-18 (104 dates): no two-year horizon yet

One year on, for the 52 dates to 2025-12-19 that have it:

| Class | Dates | Median 1-yr total return | Range | Reached 15% | Beat SPY | Median less SPY |
|---|---|---|---|---|---|---|
| CHEAP (2024-12-27 to 2025-12-05) | 22 | +55.0% | +8.3% to +88.1% | 21 | 22 | +36.9 points |
| RICH (2025-05-16 to 2025-10-17) | 13 | +30.8% | +4.7% to +53.5% | 9 | 8 | +2.7 points |
| FAIR (2025-07-18 to 2025-12-19) | 17 | +16.1% | -1.7% to +38.2% | 10 | 11 | +3.0 points |

Two-year price nearest to: XBULL on 96 dates, BULL on 39, BASE on 20 (the 155 scored dates).

## What the labels of 2022-2026 suggest (hypotheses only)

- **CHEAP and BUY were the call on all 155 scored dates and held on all 155.** Median two-year return +200.8% in 2023 and +242.3% in 2022. The same call on every date scores the same, so the class shows no skill here: one company, one rise.
- **It was right for a reason the model did not have.** The $5.92 of 2016 said nothing about aircraft engines in 2024. The model read the price as low against an old company's earnings; what the market paid for was the break-up and the growth of the engine business.
- **The more careful EPS would have done worse.** With GE's own ranges as current-year EPS, 103 of the 155 dates would have been RICH; they returned a median +161%, 121 points ahead of SPY. On the last four quarters' EPS, 29 would have been RICH (median +98%). A five-year P/E window makes
  103 RICH (+137%). Each of these is a better description of the date, and each was wrong. That is a warning about judging a rule by one outcome, not a point for the old EPS.
- **The distance to the EPP floor ranked the dates** (rank correlation with the two-year return -0.79, less SPY -0.81), and so did the entry price (-0.74). In a stock that rises almost without a break, both only say that earlier was better. The proxy composite ranked nothing (+0.14), for the fifth range in a row.
- **From May 2025 the class changes every few weeks,** and so far it sorts the one-year returns only in part: CHEAP before the first change did best, RICH beat FAIR.

**What could be used from this, once tested elsewhere:** a break-up into focused companies, with years of charges and gains in the reported figures, is a case where a P/E on reported EPS cannot price the stock in either direction. Mark such dates and read the parts instead of the class.

**Limits.** One company, one episode: 155 overlapping windows that all end between January 2024 and December 2026. The end prices sit near the highest of the stock's history.

# GE across 2008-2026 (HINDSIGHT)

Computed on 2026-12-25 by `python3 retro/tools/all_years_summary.py GE` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing. Prices before 2021-08-02 are on the shares before the 1-for-8 reverse split.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 504 | 332 (66%) | 54% | +42.5% | +11.9 | 59% |
| FAIR | 14 | 9 (64%) | 38% | +12.5% | -4.8 | 43% |
| RICH | 368 | 228 (62%) | 46% | +17.4% | -9.2 | 32% |
| All | 886 | 569 (64%) |  | +24.4% | -1.2 | 48% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 14.03-37.56 | 52/0/0 | -40.1% | -31.6 | 0 | 0 of 52 |
| 2009 | 7.06-17.07 | 53/0/0 | +42.5% | +3.0 | 29 | 33 of 53 |
| 2010 | 13.88-19.07 | 14/0/38 | +30.4% | +6.1 | 23 | 31 of 52 |
| 2011 | 14.70-21.44 | 22/7/23 | +36.0% | +4.0 | 29 | 43 of 52 |
| 2012 | 18.54-23.12 | 0/0/52 | +36.7% | -8.3 | 36 | 16 of 52 |
| 2013 | 21.13-28.03 | 0/0/53 | +17.3% | -9.5 | 1 | 46 of 53 |
| 2014 | 24.27-27.18 | 0/0/51 | +23.0% | +11.4 | 1 | 0 of 51 |
| 2015 | 23.59-31.15 | 0/0/53 | +8.3% | -13.1 | 4 | 38 of 53 |
| 2016 | 28.24-32.88 | 0/0/52 | -52.2% | -87.4 | 0 | 52 of 52 |
| 2017 | 17.45-31.61 | 7/4/41 | -59.3% | -83.0 | 0 | 41 of 52 |
| 2018 | 7.01-18.76 | 52/0/0 | -42.1% | -58.0 | 6 | 6 of 52 |
| 2019 | 7.97-11.55 | 52/0/0 | +32.3% | -15.8 | 28 | 28 of 52 |
| 2020 | 5.49-12.83 | 48/3/2 | +22.4% | -6.7 | 21 | 32 of 53 |
| 2021 | 11.11-108.74 | 49/0/3 | +31.6% | +27.9 | 25 | 48 of 52 |
| 2022 | 61.91-103.16 | 52/0/0 | +241.8% | +204.1 | 52 | 52 of 52 |
| 2023 | 71.94-127.63 | 52/0/0 | +200.8% | +154.4 | 52 | 52 of 52 |
| 2024 | 126.29-192.61 | 51/0/0 | +105.2% | +71.4 | 51 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 460 | +41.8% | +12.0 | 58% |
| tier ACCUMULATE | 26 | -5.6% | -14.6 | 31% |
| tier WATCHLIST | 44 | +40.5% | +10.1 | 77% |
| tier AVOID | 356 | +17.4% | -10.0 | 32% |
| price below the EPP floor | 486 | +35.8% | +6.4 | 56% |
| price above the EPP floor | 400 | +19.2% | -7.9 | 38% |
| CHEAP on the highest EPS of the history | 38 | -42.6% | -30.3 | 0% |
| CHEAP on a lower EPS | 466 | +48.2% | +15.5 | 64% |
| label holds in every robustness variant | 703 | +23.6% | -7.1 | 44% |
| label changes in some variant | 183 | +28.3% | +5.1 | 62% |

- **Each label beat its own base rate.** CHEAP was right on 66% of its dates, against 54% for calling every date CHEAP; RICH on 62%, against 46%; FAIR on 64% of only 14 dates, against 38%. CHEAP returned a median +42.5% over two years, RICH +17.4%.
- **Most of that edge is 2022-2024.** Without those 155 dates CHEAP is right on 177 of 349 (51%), against 323 of 731 (44%) for the same call on every date. The edge survives, but small.
- **The misses come in blocks at the turns.** CHEAP held on none of 52 dates in 2008, on none of 7 in late 2017 and on 6 of 52 in 2018: each time the stock had fallen fast and the EPS in the multiple was out of date. RICH held on none of 51 dates in 2014 and on all 52 in 2016.
- **The adjusted gap (+0.52), Ratio B (-0.51), the distance to the EPP floor (-0.47) and the P/E percentile (-0.42) ranked the two-year returns with the right sign.** The floor and the percentile were right inside 15 of 17 years. The entry price has the wrong sign across all dates (+0.16), but the reverse split of 2021 multiplies
  it by eight, so that figure means nothing here. The proxy composite is close to useless (+0.17 across all dates, wrong inside 9 of 17 years).
- **Below the floor the stock beat SPY on 270 of 486 dates (56%), above it on 152 of 400 (38%).** It was no rule: none of 52 in 2008 and 8 of 102 in 2018 and 2019.
- **The tiers do not rank in order.** WATCHLIST did better than BUY against SPY (77% to 58%), ACCUMULATE worst (31%). AVOID was right to stay away on 62%.
- **CHEAP on the highest EPS of the history failed on all 38 dates** (2008). CHEAP on a lower EPS was right on 71%.
- **The kind** is DURABLE to 2024-01-24 and CYCLICAL from the FY2023 10-K (2024-02-02). It changes the label only.
- **Not scored yet:** 104 dates from 2024-12-27. The 52 with one year behind them: CHEAP median +55.0% (22 of 22 beat SPY), RICH +30.8% (8 of 13), FAIR +16.1% (11 of 17).
- **Hypotheses, to test elsewhere and never to fold into GE's method:** (1) at a company in distress, CHEAP needs an EPS that is still being earned: the three failures had one that was not, but so did the great success of 2022-2024, so this alone does not separate them; (2) the distance to the floor is a better
  yardstick than the class; (3) when most of the ten years are excluded, the class should be read as "no opinion".
