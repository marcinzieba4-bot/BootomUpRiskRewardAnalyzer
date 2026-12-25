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
