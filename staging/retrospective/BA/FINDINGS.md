# BA retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 BA weekly dates from 2008-01-04 to 2009-12-31 (The Boeing Company, NYSE: BA). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored on 2026-12-24, only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (4ea69560b, cc4b5dad4). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today TURNAROUND, risk 2; then CYCLICAL, risk
2) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear
the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag SPY. The tables come from `retro/generators/ba/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +1.4% | -30.7% to +76.8% | 12 | 42 | -13.8% | 42 |
| FY07E $5.1 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -30.7% to -18.2% | 0 | 0 | -41.6% | 0 |
| FY08E $5.78 (2008-01-31 to 2008-12-26) | 48 | +3.6% | -26.1% to +76.8% | 12 | 42 | -10.3% | 42 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -30.7% to -18.2% | 0 | 0 | -41.6% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -5.8% | -26.1% to +3.3% | 0 | 7 | -35.0% | 7 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -8.5% | -18.4% to +7.7% | 0 | 12 | -24.8% | 12 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +10.9% | +1.4% to +73.6% | 2 | 13 | -2.4% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +65.8% | +41.1% to +76.8% | 10 | 10 | +59.5% | 10 |

Three years: 9 of 52 cleared, 31 beat SPY; range -16.2% to +94.9%. One-year returns: -60.1% to +46.1%. Two-year return less SPY: -14.4 to +36.8 points. Deepest fall inside the two years: -66.3% to -36.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-16) | 42 | +78.8% | +22.0% to +149.7% | 35 | 42 | +58.7% | 42 |
| class RICH, legacy tier AVOID (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |
| FY08E $5.78 (2009-01-02 to 2009-01-23) | 4 | +72.9% | +51.6% to +78.8% | 4 | 4 | +56.4% | 4 |
| FY09E $5.2 (2009-01-29 to 2009-04-17) | 12 | +105.3% | +73.2% to +149.7% | 12 | 12 | +80.5% | 12 |
| FY09E $4.85 (2009-04-23 to 2009-10-16) | 26 | +60.0% | +22.0% to +107.8% | 19 | 26 | +52.2% | 26 |
| FY09E $1.45 (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +72.9% | +51.6% to +78.8% | 4 | 4 | +56.4% | 4 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +105.3% | +73.2% to +149.7% | 12 | 12 | +80.5% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +80.5% | +47.8% to +107.8% | 13 | 13 | +59.4% | 13 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | +29.6% | +22.0% to +81.2% | 6 | 13 | +36.7% | 13 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |

Three years: 37 of 53 cleared, 49 beat SPY; range +38.0% to +157.9%. One-year returns: +18.4% to +131.3%. Two-year return less SPY: +5.9 to +55.6 points. Deepest fall inside the two years: -36.6% to -20.5%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 84 of 94 dates, but cleared the hurdle on only 47.** Of the 37 that held without clearing it, most of those before October 2008 lost less than SPY or gained a little. It failed on 10 dates, all between
  2008-01-04 and 2008-05-09.
- **RICH was wrong on all 11 dates.** From 2009-10-22 the stock returned +26% to +50% in two years, beat SPY on every date and cleared the hurdle on 10. The class came from the 787 and 747 charges inside the guided
  $1.45, not from the price: on the guide before the charges the same dates are CHEAP. This is the one call in the README's list that decides any outcome here.
- **The distance to the panic floor ordered the CHEAP dates.** At 30% or more under it all 38 dates cleared the hurdle (median +79%); from 15% to 30% under it 9 of 24; closer than that 0 of 32, with 10 misses, all above the floor.
  The rank correlation of the gap with the two-year return is -0.92 over the CHEAP dates. The price alone gives -0.97, so this is mostly one crash seen twice.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.91: it was highest (2.85) with a record backlog in early 2008 and lowest (1.55) after the strike quarter, when returns were best.
- **The guide kept through the strike did no harm** (no class rests on it). It was $5.775 against $3.65 reported, and the price had already fallen further.

**What could be used from this, once tested elsewhere.**

- When a RICH class appears within a week because one-off charges enter the guided EPS, check the multiple on the guide before them before acting on it. It is a reason to look twice, not a reversal rule.
- Treat a CHEAP near the floor as a weaker call than one far under it: here size would have followed the gap, not the class.
- Don't add on strong backlog alone while the price is near its high.

These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-24 only after the point-in-time build, validation, README section and firewall result were committed and pushed (594f110c7, a56bd17c7). Same labels and same warning as
above: hypotheses, never inputs. Every date has its 6-month, 1-, 2- and 3-year horizons. Tables from `retro/generators/ba/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-11-05) | 26 | +10.4% | +1.8% to +36.5% | 1 | 3 | +2.8% | 23 |
| class FAIR, legacy tier WATCHLIST (2010-01-28 to 2010-12-31) | 23 | +19.7% | +14.1% to +25.8% | 0 | 5 | +12.2% | 18 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-05 to 2010-02-12) | 2 | +35.8% | +31.3% to +35.8% | 1 | 2 | +20.1% | 2 |
| class FAIR, legacy tier AVOID (2010-03-12 to 2010-03-12) | 1 | +10.2% | +10.2% to +10.2% | 0 | 0 | +0.9% | 1 |
| FY09E $1.45 (2010-01-08 to 2010-01-22) | 3 | +28.2% | +25.6% to +36.5% | 1 | 3 | +15.0% | 0 |
| FY10E $3.85 (2010-01-28 to 2010-04-16) | 12 | +14.1% | +4.7% to +35.8% | 1 | 2 | +3.7% | 12 |
| FY10E $3.65 (2010-04-22 to 2010-10-15) | 26 | +15.7% | +1.8% to +23.6% | 0 | 0 | +8.2% | 21 |
| FY10E $3.9 (2010-10-21 to 2010-12-31) | 11 | +19.7% | +3.0% to +23.1% | 0 | 5 | +12.5% | 11 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +28.2% | +25.6% to +36.5% | 1 | 3 | +15.0% | 0 |
| latest print Q4 2009 (2010-01-28 to 2010-04-16) | 12 | +14.1% | +4.7% to +35.8% | 1 | 2 | +3.7% | 12 |
| latest print Q1 2010 (2010-04-22 to 2010-07-23) | 14 | +14.4% | +1.8% to +23.6% | 0 | 0 | +7.1% | 14 |
| latest print Q2 2010 (2010-07-29 to 2010-10-15) | 12 | +16.5% | +6.9% to +19.6% | 0 | 0 | +9.5% | 7 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +19.7% | +3.0% to +23.1% | 0 | 5 | +12.5% | 11 |

Three years: 32 of 52 cleared, 32 beat SPY; range +21.9% to +123.9%. One-year returns: -8.3% to +27.0%. Two-year return less SPY: -22.7 to +11.3 points. Deepest fall inside the two years: -28.2%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-07-22) | 25 | +22.7% | +7.5% to +52.0% | 7 | 12 | +2.1% | 13 |
| class FAIR, legacy tier WATCHLIST (2011-01-27 to 2011-12-30) | 7 | +53.2% | +11.2% to +90.3% | 5 | 6 | +13.6% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-05 to 2011-11-25) | 16 | +94.7% | +68.0% to +117.7% | 16 | 16 | +41.9% | 16 |
| class CHEAP, legacy tier WATCHLIST (2011-09-16 to 2011-12-16) | 4 | +93.4% | +82.5% to +94.9% | 4 | 4 | +38.4% | 4 |
| FY10E $3.9 (2011-01-07 to 2011-01-21) | 3 | +14.2% | +9.5% to +14.7% | 0 | 0 | +4.6% | 3 |
| FY11E $3.9 (2011-01-27 to 2011-07-22) | 26 | +24.3% | +7.5% to +53.2% | 9 | 15 | +2.5% | 13 |
| FY11E $4 (2011-07-28 to 2011-10-21) | 13 | +82.5% | +54.5% to +103.6% | 13 | 13 | +39.2% | 12 |
| FY11E $4.35 (2011-10-27 to 2011-12-30) | 10 | +99.8% | +89.4% to +117.7% | 10 | 10 | +41.8% | 8 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +14.2% | +9.5% to +14.7% | 0 | 0 | +4.6% | 3 |
| latest print Q4 2010 (2011-01-27 to 2011-04-21) | 13 | +19.9% | +7.5% to +28.3% | 0 | 4 | +1.6% | 10 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +42.3% | +22.7% to +53.2% | 9 | 11 | +6.1% | 3 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +82.5% | +54.5% to +103.6% | 13 | 13 | +39.2% | 12 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +99.8% | +89.4% to +117.7% | 10 | 10 | +41.8% | 8 |

Three years: 52 of 52 cleared, 52 beat SPY; range +69.0% to +129.2%. One-year returns: -8.6% to +31.5%. Two-year return less SPY: -10.5 to +61.4 points. Deepest fall inside the two years: -28.2% to -13.0%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-01-20) | 3 | +92.1% | +90.9% to +93.6% | 3 | 3 | +40.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2012-01-26 to 2012-05-04) | 11 | +74.0% | +66.1% to +86.4% | 11 | 11 | +50.0% | 11 |
| class CHEAP, legacy tier ACCUMULATE (2012-03-09 to 2012-10-19) | 21 | +79.3% | +69.3% to +107.5% | 21 | 21 | +70.9% | 21 |
| class CHEAP, legacy tier BUY (2012-08-24 to 2012-12-28) | 17 | +84.5% | +69.7% to +91.5% | 17 | 17 | +79.5% | 17 |
| FY11E $4.35 (2012-01-06 to 2012-01-20) | 3 | +92.1% | +90.9% to +93.6% | 3 | 3 | +40.7% | 0 |
| FY12E $4.15 (2012-01-26 to 2012-04-20) | 13 | +75.6% | +66.1% to +86.4% | 13 | 13 | +51.8% | 13 |
| FY12E $4.25 (2012-04-26 to 2012-07-20) | 13 | +84.0% | +72.3% to +107.5% | 13 | 13 | +70.6% | 13 |
| FY12E $4.5 (2012-07-26 to 2012-10-19) | 13 | +77.3% | +69.3% to +91.5% | 13 | 13 | +79.4% | 13 |
| FY12E $4.88 (2012-10-25 to 2012-12-28) | 10 | +83.6% | +69.7% to +89.0% | 10 | 10 | +74.8% | 10 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +92.1% | +90.9% to +93.6% | 3 | 3 | +40.7% | 0 |
| latest print Q4 2011 (2012-01-26 to 2012-04-20) | 13 | +75.6% | +66.1% to +86.4% | 13 | 13 | +51.8% | 13 |
| latest print Q1 2012 (2012-04-26 to 2012-07-20) | 13 | +84.0% | +72.3% to +107.5% | 13 | 13 | +70.6% | 13 |
| latest print Q2 2012 (2012-07-26 to 2012-10-19) | 13 | +77.3% | +69.3% to +91.5% | 13 | 13 | +79.4% | 13 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +83.6% | +69.7% to +89.0% | 10 | 10 | +74.8% | 10 |

Three years: 52 of 52 cleared, 52 beat SPY; range +81.3% to +123.3%. One-year returns: +0.4% to +95.0%. Two-year return less SPY: +19.9 to +52.0 points. Deepest fall inside the two years: -18.0% to -13.0%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-22) | 8 | +99.7% | +73.5% to +113.4% | 8 | 8 | +70.4% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2013-03-01 to 2013-03-01) | 1 | +102.0% | +102.0% to +102.0% | 1 | 1 | +67.8% | 1 |
| class FAIR, legacy tier ACCUMULATE (2013-03-08 to 2013-04-05) | 5 | +81.5% | +79.4% to +95.0% | 5 | 5 | +53.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-04-12 to 2013-05-10) | 5 | +67.7% | +60.0% to +79.6% | 5 | 5 | +45.9% | 0 |
| class RICH, legacy tier AVOID (2013-05-17 to 2013-12-31) | 34 | +28.1% | +6.9% to +54.3% | 15 | 20 | +27.4% | 14 |
| FY12E $4.88 (2013-01-04 to 2013-01-25) | 4 | +81.5% | +73.5% to +85.9% | 4 | 4 | +70.4% | 4 |
| FY13E $5.1 (2013-01-31 to 2013-07-19) | 25 | +67.7% | +40.0% to +113.4% | 25 | 25 | +45.9% | 5 |
| FY13E $5.2 (2013-07-25 to 2013-10-18) | 13 | +28.1% | +15.5% to +46.2% | 5 | 10 | +27.4% | 3 |
| FY13E $5.47 (2013-10-24 to 2013-12-31) | 11 | +14.3% | +6.9% to +18.5% | 0 | 0 | +5.3% | 11 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +81.5% | +73.5% to +85.9% | 4 | 4 | +70.4% | 4 |
| latest print Q4 2012 (2013-01-31 to 2013-04-19) | 12 | +95.0% | +76.1% to +113.4% | 12 | 12 | +60.3% | 5 |
| latest print Q1 2013 (2013-04-25 to 2013-07-19) | 13 | +47.7% | +40.0% to +67.7% | 13 | 13 | +34.9% | 0 |
| latest print Q2 2013 (2013-07-25 to 2013-10-18) | 13 | +28.1% | +15.5% to +46.2% | 5 | 10 | +27.4% | 3 |
| latest print Q3 2013 (2013-10-24 to 2013-12-31) | 11 | +14.3% | +6.9% to +18.5% | 0 | 0 | +5.3% | 11 |

Three years: 18 of 53 cleared, 28 beat SPY; range +14.6% to +91.8%. One-year returns: -7.6% to +91.4%. Two-year return less SPY: -7.7 to +69.6 points. Deepest fall inside the two years: -20.7% to -18.0%.

## What the 2010-2013 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 80 | +82.7% | +31.3% to +117.7% | 79 | 80 | 80 |
| FAIR | 44 | +23.8% | +10.2% to +95.0% | 18 | 24 | 22 |
| RICH | 85 | +18.3% | +1.8% to +54.3% | 23 | 35 | 50 |
| all dates | 209 | +44.7% | +1.8% to +117.7% | 120 | 139 | 152 |

- **CHEAP held on all 80 dates and cleared the hurdle on 79.** It covers the fall of August 2011 and nearly all of 2012, while the price stood at $58-78. The base rate is high too: every date of August 2011 to April 2013 cleared it.
- **RICH held on 50 of 85, and never lost money over two years.** It missed three stretches: the three dates of January 2010 (the $1.45 guide with the 2009 charges in it), April to July 2011 and May to October 2013. In the last the stock
  re-rated from 19x to 24x while the class already said RICH.
- **The two ends of the P/E range were right, the middle was not.** From 2010-01-28, RICH below the 60th percentile held on 32 of 38 dates and above the 80th on 14 of 16; between the 60th and 80th on 4 of 28. Most of the first group is 2010, and
  most of the middle is the first half of the 2013 run, so this may be two episodes and no pattern.
- **Ratio B ordered the dates best** (rank correlation with the two-year return -0.78 over all 209), then the adjusted gap (+0.67) and the P/E (-0.66). Inside the RICH class none of them ordered anything (-0.16 to +0.33).
- **The distance to the panic floor did less than in 2008-2009** (-0.41, against -0.92 over that range's CHEAP dates).
- **Leaving FY2009 out.** With 2009 at GAAP, RICH would hold on 69 of 111 and CHEAP on 69 of 69; on the derived figure before the charges, 41 of 81 and 56 of 58. No reading is clearly better on hit rate. The rule was not chosen for this.
- **Core EPS.** On the core guide 22 RICH dates of 2013 become FAIR and 10 FAIR dates CHEAP; those 10 all held, and RICH would hold on 48 of 63. The company's core figure read 2013 better than GAAP did. One year of one stock, and the
  pension cost it leaves out is real.

**What could be used from this, once tested elsewhere.**

- A Ratio B under about 1.1 was the setting to act on: the tiers BUY and ACCUMULATE cleared the hurdle on 69 of 70 dates.
- RICH was a reason not to add, not a reason to sell: the median two-year return after it was still +18%, and it was early by months in 2011 and 2013.
- When a company starts to publish a second EPS, run both. If the class differs, the call rests on what the difference leaves out (here pension cost), so decide that question first.
- Be wary of a RICH or CHEAP that few robustness variants support, but don't rely on the count alone: RICH held on 15 of 20 with all eight agreeing and on 16 of 37 with seven.

These are observations on one stock through one recovery, with overlapping two-year windows (about two independent observations a range). They are not evidence for a rule.

# 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, scored on 2026-12-24 only after the point-in-time build, validation, README section and firewall result were committed and pushed (b0ae5e4b3, 9f713007a). Same labels and same warning as
above: hypotheses, never inputs. Every date has its 6-month, 1-, 2- and 3-year horizons. Tables from `retro/generators/ba/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-07-18) | 28 | +4.6% | -11.2% to +16.5% | 0 | 1 | +5.1% | 27 |
| class FAIR, legacy tier WATCHLIST (2014-07-24 to 2014-12-19) | 19 | +15.0% | +4.5% to +36.8% | 1 | 7 | +6.2% | 17 |
| class FAIR, legacy tier AVOID (2014-11-21 to 2014-12-26) | 4 | +21.1% | +16.7% to +26.0% | 0 | 4 | +0.1% | 4 |
| FY13E $5.47 (2014-01-10 to 2014-01-24) | 3 | -4.0% | -5.9% to -3.8% | 0 | 0 | +2.3% | 3 |
| FY14E $6.2 (2014-01-30 to 2014-07-18) | 25 | +5.5% | -11.2% to +16.5% | 0 | 1 | +5.4% | 24 |
| FY14E $6.95 (2014-07-24 to 2014-10-17) | 13 | +11.9% | +4.5% to +18.1% | 0 | 1 | +6.6% | 13 |
| FY14E $7 (2014-10-23 to 2014-12-26) | 10 | +21.1% | +16.7% to +36.8% | 1 | 10 | +5.1% | 8 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | -4.0% | -5.9% to -3.8% | 0 | 0 | +2.3% | 3 |
| latest print Q4 2013 (2014-01-30 to 2014-04-17) | 12 | +4.6% | -11.2% to +16.5% | 0 | 1 | +11.3% | 11 |
| latest print Q1 2014 (2014-04-24 to 2014-07-18) | 13 | +6.0% | +0.7% to +10.2% | 0 | 0 | +4.1% | 13 |
| latest print Q2 2014 (2014-07-24 to 2014-10-17) | 13 | +11.9% | +4.5% to +18.1% | 0 | 1 | +6.6% | 13 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | +21.1% | +16.7% to +36.8% | 1 | 10 | +5.1% | 8 |

Three years: 32 of 51 cleared, 48 beat SPY; range +19.8% to +151.4%. One-year returns: -5.2% to +29.0%. Two-year return less SPY: -17.0 to +19.9 points. Deepest fall inside the two years: -31.5% to -20.7%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2015-01-02 to 2015-01-16) | 3 | +26.4% | +26.0% to +27.6% | 0 | 3 | +2.4% | 3 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-12-31) | 20 | +84.3% | +14.5% to +119.4% | 16 | 19 | +32.8% | 1 |
| class FAIR, legacy tier WATCHLIST (2015-01-29 to 2015-10-16) | 30 | +39.4% | +16.2% to +101.4% | 18 | 30 | +8.3% | 12 |
| FY14E $7 (2015-01-02 to 2015-01-23) | 4 | +26.4% | +23.2% to +27.6% | 0 | 4 | +2.4% | 3 |
| FY15E $8.2 (2015-01-29 to 2015-07-17) | 25 | +26.0% | +14.5% to +48.5% | 10 | 24 | -1.8% | 13 |
| FY15E $7.7 (2015-07-23 to 2015-10-16) | 13 | +86.2% | +51.4% to +101.4% | 13 | 13 | +31.4% | 0 |
| FY15E $7.75 (2015-10-22 to 2015-12-31) | 11 | +91.1% | +81.5% to +119.4% | 11 | 11 | +38.3% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +26.4% | +23.2% to +27.6% | 0 | 4 | +2.4% | 3 |
| latest print Q4 2014 (2015-01-29 to 2015-04-17) | 12 | +23.7% | +14.5% to +25.4% | 0 | 11 | -7.5% | 10 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +39.4% | +26.0% to +48.5% | 10 | 13 | +8.3% | 3 |
| latest print Q2 2015 (2015-07-23 to 2015-10-16) | 13 | +86.2% | +51.4% to +101.4% | 13 | 13 | +31.4% | 0 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +91.1% | +81.5% to +119.4% | 11 | 11 | +38.3% | 0 |

Three years: 53 of 53 cleared, 53 beat SPY; range +116.7% to +203.6%. One-year returns: -24.9% to +14.1%. Two-year return less SPY: -1.0 to +80.6 points. Deepest fall inside the two years: -31.5% to -25.0%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-06-24) | 11 | +175.6% | +146.3% to +188.9% | 11 | 11 | +102.8% | 0 |
| class CHEAP, legacy tier WATCHLIST (2016-01-22 to 2016-01-22) | 1 | +179.3% | +179.3% to +179.3% | 1 | 1 | +79.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2016-01-28 to 2016-02-26) | 3 | +216.6% | +199.3% to +217.6% | 3 | 3 | +104.1% | 3 |
| class FAIR, legacy tier ACCUMULATE (2016-02-05 to 2016-03-11) | 3 | +193.0% | +176.5% to +193.5% | 3 | 3 | +98.6% | 0 |
| class CHEAP, legacy tier BUY (2016-02-12 to 2016-02-12) | 1 | +226.3% | +226.3% to +226.3% | 1 | 1 | +116.0% | 1 |
| class RICH, legacy tier WATCHLIST (2016-03-18 to 2016-07-22) | 10 | +167.4% | +151.0% to +190.4% | 10 | 10 | +119.1% | 0 |
| class RICH, legacy tier AVOID (2016-07-28 to 2016-12-30) | 23 | +166.5% | +100.9% to +197.6% | 23 | 23 | +133.7% | 0 |
| FY15E $7.75 (2016-01-08 to 2016-01-22) | 3 | +175.6% | +146.3% to +179.3% | 3 | 3 | +75.7% | 1 |
| FY16E $8.55 (2016-01-28 to 2016-07-22) | 26 | +176.5% | +151.0% to +226.3% | 26 | 26 | +106.5% | 4 |
| FY16E $6.5 (2016-07-28 to 2016-10-21) | 13 | +178.7% | +163.9% to +197.6% | 13 | 13 | +145.3% | 0 |
| FY16E $7.2 (2016-10-27 to 2016-12-30) | 10 | +136.0% | +100.9% to +164.9% | 10 | 10 | +127.3% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +175.6% | +146.3% to +179.3% | 3 | 3 | +75.7% | 1 |
| latest print Q4 2015 (2016-01-28 to 2016-04-22) | 13 | +176.5% | +151.0% to +226.3% | 13 | 13 | +101.6% | 4 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +174.4% | +159.0% to +190.4% | 13 | 13 | +122.8% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +178.7% | +163.9% to +197.6% | 13 | 13 | +145.3% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +136.0% | +100.9% to +164.9% | 10 | 10 | +127.3% | 0 |

Three years: 52 of 52 cleared, 52 beat SPY; range +123.0% to +294.5%. One-year returns: +25.7% to +100.7%. Two-year return less SPY: +89.9 to +179.1 points. Deepest fall inside the two years: -25.0% to -10.5%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +84.4% | +16.3% to +151.5% | 48 | 49 | +78.8% | 3 |
| FY16E $7.2 (2017-01-06 to 2017-01-20) | 3 | +130.1% | +113.5% to +136.5% | 3 | 3 | +116.9% | 0 |
| FY17E $10.3 (2017-01-26 to 2017-04-21) | 13 | +126.5% | +113.5% to +151.5% | 13 | 13 | +101.4% | 0 |
| FY17E $10.4 (2017-04-27 to 2017-07-21) | 13 | +91.0% | +81.8% to +115.0% | 13 | 13 | +89.7% | 0 |
| FY17E $11.2 (2017-07-27 to 2017-10-20) | 13 | +50.9% | +35.4% to +58.3% | 13 | 13 | +50.3% | 0 |
| FY17E $11.3 (2017-10-26 to 2017-12-29) | 10 | +37.4% | +16.3% to +47.5% | 6 | 7 | +36.6% | 3 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +130.1% | +113.5% to +136.5% | 3 | 3 | +116.9% | 0 |
| latest print Q4 2016 (2017-01-26 to 2017-04-21) | 13 | +126.5% | +113.5% to +151.5% | 13 | 13 | +101.4% | 0 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +91.0% | +81.8% to +115.0% | 13 | 13 | +89.7% | 0 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +50.9% | +35.4% to +58.3% | 13 | 13 | +50.3% | 0 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +37.4% | +16.3% to +47.5% | 6 | 7 | +36.6% | 3 |

Three years: 9 of 52 cleared, 10 beat SPY; range -34.2% to +122.8%. One-year returns: +5.5% to +118.3%. Two-year return less SPY: -7.9 to +130.4 points. Deepest fall inside the two years: -27.3% to -25.0%.

## What the 2014-2017 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 5 | +216.6% | +179.3% to +226.3% | 5 | 5 | 5 |
| FAIR | 70 | +30.2% | +4.5% to +193.5% | 33 | 58 | 36 |
| RICH | 133 | +86.8% | -11.2% to +197.6% | 97 | 102 | 31 |
| all dates | 208 | +64.2% | -11.2% to +226.3% | 135 | 165 | 72 |

- **RICH was wrong on 102 of 133 dates.** It held on 27 of the 28 in 2014, on one in 2015, on none in 2016 and on the last three of 2017. From July 2015 on, 124 of 128 dates of any class cleared the hurdle.
- **CHEAP held on all 5 dates,** in January and February 2016 at $109-125, and those are the best returns of the range. Every other date of early 2016 did nearly as well, so this says little about the label.
- **The charges cost the most.** The 26 RICH dates from 2016-07-28 to 2017-01-20 carry $3.47 a share of charges in the anchor; all 26 cleared the hurdle (median +164%). With the charges of 2015 and 2016 added back the range has 17 CHEAP dates, all
  of which cleared it, and 88 RICH dates instead of 133, of which 52 still did. It is the pattern of October 2009 a second time.
- **2017 was not about charges.** All 52 dates are RICH under nearly every tested call and 48 cleared the hurdle within two years. Three years told another story: 9 of 52 cleared, and 38 lost money (all but four of the dates from 2017-03-17 on).
- **Agreement among the robustness variants gave no comfort.** RICH with all eight variants agreeing held on 8 of 77 dates; with seven, on 19 of 33. A class that no assumption changes can still be wrong.
- **Ratio B, the best sorter of 2010-2013, sorted nothing here** (rank correlation with the two-year return -0.05 over all 208; it is infinite on 56 dates). The P/E did a little (-0.45), and within each of 2014, 2016 and 2017 the cheaper dates did
  better (-0.80, -0.56, -0.86), but not across years.
- **Strong signals came before weak returns,** as in 2008: the proxy composite has a rank correlation of -0.63 with the two-year return.
- **Core EPS would not have helped.** On the core guides CHEAP has 24 dates and only 4 cleared the hurdle; 103 of 112 RICH dates did. This is the opposite of 2013.

**What could be used from this, once tested elsewhere.**

- Two ranges now show it for this stock: when RICH appears because charges enter the guided EPS, run the class on the guide without them before acting. Here that would have kept 45 dates out of RICH, and all cleared the hurdle.
- Do not sell or short on RICH alone. In four years it cost a holder more often than it helped, with a median two-year return of +87%.
- RICH near the top of its P/E range was a poor two-year timing signal and a fair three-year warning in 2017. Reducing in steps fits that better than one exit, but the warning is one event.
- A CHEAP class was rare and brief (five dates within six weeks); a rule for it has to be ready before it appears.

These are observations on one stock through one re-rating, with overlapping two-year windows (about two independent observations a range). They are not evidence for a rule.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-24 only after the point-in-time build, validation, README section and firewall result were committed and pushed (47dc77e5c, 585cf3cba). Same labels and same warning as
above: hypotheses, never inputs. Every date has its 6-month, 1-, 2- and 3-year horizons. Tables from `retro/generators/ba/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-09) | 40 | -47.0% | -58.4% to +12.6% | 0 | 0 | -15.9% | 40 |
| class FAIR, legacy tier WATCHLIST (2018-03-23 to 2018-07-06) | 4 | -49.7% | -62.3% to -39.8% | 0 | 0 | +2.3% | 0 |
| class RICH, legacy tier WATCHLIST (2018-08-10 to 2018-11-30) | 3 | -36.7% | -43.6% to -36.3% | 0 | 0 | -36.8% | 3 |
| class FAIR, legacy tier BUY (2018-11-23 to 2018-12-28) | 3 | -28.5% | -29.0% to -24.6% | 0 | 0 | -34.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-12-07 to 2018-12-14) | 2 | -23.1% | -25.1% to -23.1% | 0 | 0 | -36.7% | 0 |
| FY17E $11.3 (2018-01-05 to 2018-01-26) | 4 | +2.6% | -1.5% to +12.6% | 0 | 0 | +8.6% | 4 |
| FY18E $16 (2018-02-01 to 2018-04-20) | 12 | -31.6% | -62.3% to +5.2% | 0 | 0 | +2.3% | 10 |
| FY18E $16.5 (2018-04-26 to 2018-10-19) | 26 | -47.8% | -58.4% to -33.9% | 0 | 0 | -21.8% | 24 |
| FY18E $17 (2018-10-25 to 2018-12-28) | 10 | -29.0% | -55.1% to -23.1% | 0 | 0 | -36.9% | 5 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +2.6% | -1.5% to +12.6% | 0 | 0 | +8.6% | 4 |
| latest print Q4 2017 (2018-02-01 to 2018-04-20) | 12 | -31.6% | -62.3% to +5.2% | 0 | 0 | +2.3% | 10 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | -47.0% | -58.4% to -33.9% | 0 | 0 | -15.4% | 11 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | -49.5% | -54.8% to -43.6% | 0 | 0 | -27.8% | 13 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | -29.0% | -55.1% to -23.1% | 0 | 0 | -36.9% | 5 |

Three years: 0 of 52 cleared, 0 beat SPY; range -40.8% to -17.0%. One-year returns: -4.4% to +29.9%. Two-year return less SPY: -83.2 to -9.2 points. Deepest fall inside the two years: -78.4% to -27.3%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2019-01-04 to 2019-12-06) | 16 | -34.0% | -45.2% to -26.8% | 0 | 0 | -40.9% | 16 |
| class RICH, legacy tier WATCHLIST (2019-01-11 to 2019-11-22) | 12 | -38.5% | -43.7% to -32.4% | 0 | 0 | -42.8% | 12 |
| class RICH, legacy tier AVOID (2019-01-18 to 2019-01-25) | 2 | -41.2% | -41.3% to -41.2% | 0 | 0 | -47.6% | 2 |
| class CHEAP, legacy tier BUY (2019-01-31 to 2019-04-18) | 7 | -32.1% | -47.0% to -27.7% | 0 | 0 | -51.4% | 0 |
| class FAIR, legacy tier BUY (2019-02-08 to 2019-02-08) | 1 | -45.6% | -45.6% to -45.6% | 0 | 0 | -54.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-02-15 to 2019-03-08) | 4 | -47.2% | -47.9% to -45.0% | 0 | 0 | -57.5% | 0 |
| class RICH, legacy tier BUY (2019-05-31 to 2019-12-27) | 10 | -35.7% | -41.9% to -25.9% | 0 | 0 | -35.2% | 10 |
| FY18E $17 (2019-01-04 to 2019-01-25) | 4 | -38.5% | -41.3% to -34.9% | 0 | 0 | -45.1% | 4 |
| FY19E $22 (2019-01-31 to 2019-04-18) | 12 | -32.5% | -47.9% to -27.7% | 0 | 0 | -52.6% | 0 |
| FY19E $17.9 (2019-04-25 to 2019-12-27) | 36 | -36.0% | -45.2% to -25.9% | 0 | 0 | -40.9% | 36 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -38.5% | -41.3% to -34.9% | 0 | 0 | -45.1% | 4 |
| latest print Q4 2018 (2019-01-31 to 2019-04-18) | 12 | -32.5% | -47.9% to -27.7% | 0 | 0 | -52.6% | 0 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | -32.4% | -43.5% to -25.9% | 0 | 0 | -43.8% | 13 |
| latest print Q2 2019 (2019-07-25 to 2019-10-18) | 13 | -38.5% | -43.7% to -29.4% | 0 | 0 | -40.5% | 13 |
| latest print Q3 2019 (2019-10-24 to 2019-12-27) | 10 | -37.8% | -45.2% to -36.0% | 0 | 0 | -35.2% | 10 |

Three years: 0 of 52 cleared, 0 beat SPY; range -65.6% to -31.5%. One-year returns: -71.5% to +4.2%. Two-year return less SPY: -98.2 to -72.2 points. Deepest fall inside the two years: -78.4% to -72.7%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-12-31) | 17 | -29.7% | -40.4% to -11.0% | 0 | 0 | -28.1% | 17 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-11-13) | 36 | -5.1% | -33.0% to +103.0% | 3 | 1 | +12.6% | 3 |
| FY19E $17.9 (2020-01-03 to 2020-01-24) | 4 | -35.9% | -36.9% to -29.7% | 0 | 0 | -30.6% | 4 |
| FY20E $17.9 (2020-01-30 to 2020-12-31) | 49 | -12.2% | -40.4% to +103.0% | 3 | 1 | +7.9% | 16 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | -35.9% | -36.9% to -29.7% | 0 | 0 | -30.6% | 4 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +3.5% | -40.4% to +103.0% | 3 | 1 | +30.8% | 9 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | -15.9% | -33.0% to +11.6% | 0 | 0 | +9.9% | 0 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | -10.5% | -28.0% to -1.6% | 0 | 0 | +7.4% | 0 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | -12.9% | -22.1% to +1.4% | 0 | 0 | -22.3% | 7 |

Three years: 4 of 53 cleared, 8 beat SPY; range -40.7% to +115.5%. One-year returns: -39.3% to +169.3%. Two-year return less SPY: -88.6 to +3.7 points. Deepest fall inside the two years: -72.7% to -37.4%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-04-23) | 10 | -16.0% | -24.6% to +4.8% | 0 | 0 | -31.6% | 10 |
| class CHEAP, legacy tier BUY (2021-01-28 to 2021-12-31) | 42 | -3.6% | -17.6% to +37.2% | 1 | 8 | -14.8% | 8 |
| FY20E $17.9 (2021-01-08 to 2021-01-22) | 3 | +1.5% | +0.4% to +4.8% | 0 | 0 | -19.6% | 3 |
| FY21E $17.9 (2021-01-28 to 2021-12-31) | 49 | -10.7% | -24.6% to +37.2% | 1 | 8 | -18.6% | 15 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +1.5% | +0.4% to +4.8% | 0 | 0 | -19.6% | 3 |
| latest print Q4 2020 (2021-01-28 to 2021-04-23) | 13 | -13.9% | -24.6% to +7.1% | 0 | 0 | -28.9% | 7 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | -12.2% | -17.6% to -2.1% | 0 | 0 | -25.8% | 0 |
| latest print Q2 2021 (2021-07-29 to 2021-10-22) | 13 | +0.0% | -17.2% to +6.6% | 0 | 2 | -10.8% | 2 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | +17.8% | -13.5% to +37.2% | 1 | 6 | +3.3% | 6 |

Three years: 0 of 52 cleared, 0 beat SPY; range -34.3% to +9.1%. One-year returns: -48.6% to +10.6%. Two-year return less SPY: -25.5 to +32.3 points. Deepest fall inside the two years: -57.0% to -48.7%.

## What the 2018-2021 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 85 | -7.3% | -47.0% to +103.0% | 4 | 9 | 11 |
| FAIR | 14 | -45.3% | -62.3% to -23.1% | 0 | 0 | 0 |
| RICH | 110 | -36.7% | -58.4% to +12.6% | 0 | 0 | 110 |
| all dates | 209 | -25.9% | -62.3% to +103.0% | 4 | 9 | 121 |

- **RICH held on all 110 dates,** after being wrong on 102 of 133 in 2014-2017. Nearly every date of the range did badly, though: 175 of 209 lost money over two years and only 4 cleared the hurdle, so a RICH label could hardly fail.
- **CHEAP was wrong on 74 of 85 dates.** The seven of early 2019 rest on the $22.00 guide that no longer stood three months later (all lost 27% or more). The 78 of 2020 and 2021 rest on 2018's $17.85, which the company did not earn again inside their two years.
- **The stale anchor is the lesson of the range.** On the derived $7.62 for 2019, 74 of those 78 dates turn RICH and 4 FAIR; 67 of the 78 missed both tests of CHEAP. It is the mirror of 2009 and 2016, when charges pushed the anchor down and
  RICH was wrong: here the loss years left the history and the anchor stayed too high.
- **Voiding the 2019 range helped.** The 33 dates it moves would mostly have been CHEAP on the old range; all 33 are RICH and fell 26% or more in two years.
- **BUY tiers fared no better:** 126 dates, median -13.3%, 4 cleared. On 37 dates the class was RICH and the tier BUY; the class held on all of them (median -25.9%).
- **Within a year of crisis the depth of the fall sorted returns.** The P/E and ratio B have rank correlations of -0.82 and -0.84 with the two-year return in 2020, and -0.79 and -0.76 in 2021, but 0.09 and 0.10 in 2018. All four dates that cleared the hurdle
  came at $95-193: March 20, April 3 and April 24, 2020, and December 17, 2021.
- **Agreement among the variants gave no comfort again.** With all eight agreeing the call held on 91 of 161 dates, with fewer on 30 of 48.

**What could be used from this, once tested elsewhere.**

- Ask how old the anchor is before acting on CHEAP. Where the last full year's EPS stands because the later years are losses, the label says "low against a past year". For this stock such a CHEAP held on 11 of 78 dates.
- When a company says its guide leaves out a known event, treat the guide as gone the same day and size down first. Here every one of the 40 dates that followed lost between 26% and 45% over two years, dividends included.
- When class and tier disagree (RICH with BUY), the class was the better guide on all 37 dates. Waiting cost nothing.
- Panic lows paid only for speed: 3 of the 7 CHEAP dates from 2020-03-13 to 04-24 cleared the hurdle, none of the 13 after them. A buyer needs the order size and price fixed before the fall.

These are observations on one stock through one accident-and-pandemic episode, with overlapping two-year windows (about two independent observations a range). They are not evidence for a rule.

# 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored on 2026-12-24 (closes to December 23) only after the point-in-time build, validation, README section and firewall result were committed and pushed (6a0365548 and
2ee1f7352). Same labels and same warning as above: hypotheses, never inputs. 155 dates, to 2024-12-20, have a two-year horizon; 104 do not. Tables from `retro/generators/ba/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +8.3% | -17.3% to +54.6% | 6 | 6 | +20.5% | 8 |
| FY21E $17.9 (2022-01-07 to 2022-01-21) | 3 | +4.7% | -3.7% to +15.5% | 0 | 1 | -1.3% | 1 |
| FY22E $17.9 (2022-01-27 to 2022-12-30) | 49 | +8.3% | -17.3% to +54.6% | 6 | 5 | +21.4% | 7 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +4.7% | -3.7% to +15.5% | 0 | 1 | -1.3% | 1 |
| latest print Q4 2021 (2022-01-27 to 2022-04-22) | 13 | -0.3% | -6.8% to +10.9% | 0 | 0 | +12.0% | 0 |
| latest print Q1 2022 (2022-04-28 to 2022-07-22) | 13 | +32.0% | +8.4% to +54.6% | 6 | 5 | +46.4% | 7 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +11.9% | -3.4% to +25.6% | 0 | 0 | +29.0% | 0 |
| latest print Q3 2022 (2022-10-27 to 2022-12-30) | 10 | -7.3% | -17.3% to +10.9% | 0 | 0 | +3.9% | 0 |

Three years: 13 of 52 cleared, 5 beat SPY; range -26.1% to +78.3%. One-year returns: -5.2% to +71.1%. Two-year return less SPY: -69.7 to +15.2 points. Deepest fall inside the two years: -48.7% to -36.5%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | -4.1% | -35.4% to +23.6% | 0 | 0 | -17.4% | 0 |
| FY22E $17.9 (2023-01-06 to 2023-01-20) | 3 | -19.8% | -20.3% to -17.3% | 0 | 0 | -17.1% | 0 |
| FY23E $17.9 (2023-01-26 to 2023-12-29) | 49 | -3.9% | -35.4% to +23.6% | 0 | 0 | -17.5% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -19.8% | -20.3% to -17.3% | 0 | 0 | -17.1% | 0 |
| latest print Q4 2022 (2023-01-26 to 2023-04-21) | 13 | -18.4% | -35.4% to -8.4% | 0 | 0 | -17.8% | 0 |
| latest print Q1 2023 (2023-04-27 to 2023-07-21) | 13 | -0.8% | -13.6% to +8.3% | 0 | 0 | -18.1% | 0 |
| latest print Q2 2023 (2023-07-27 to 2023-10-20) | 13 | +5.0% | -4.1% to +20.4% | 0 | 0 | -13.7% | 0 |
| latest print Q3 2023 (2023-10-26 to 2023-12-29) | 10 | -15.7% | -22.2% to +23.6% | 0 | 0 | -11.4% | 0 |

Three years: 51 of 52 dates have the horizon; none cleared, none beat SPY; range -43.2% to +20.4%. One-year returns: -37.1% to +16.9%. Two-year return less SPY: -76.8 to -33.9 points. Deepest fall inside the two years: -48.3% to -47.6%.

## 2024 (52 dates, 51 scored)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | +20.8% | -11.8% to +39.6% | 5 | 0 | +23.1% | 5 |
| FY23E $17.9 (2024-01-05 to 2024-01-26) | 4 | +15.2% | -8.4% to +20.9% | 0 | 0 | -6.2% | 0 |
| FY24E $17.9 (2024-02-01 to 2024-12-20) | 47 | +21.2% | -11.8% to +39.6% | 5 | 0 | +23.8% | 5 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +15.2% | -8.4% to +20.9% | 0 | 0 | -6.2% | 0 |
| latest print Q4 2023 (2024-02-01 to 2024-04-19) | 12 | +15.0% | -1.3% to +31.5% | 0 | 0 | +9.8% | 0 |
| latest print Q1 2024 (2024-04-25 to 2024-07-26) | 14 | +23.6% | +12.1% to +39.3% | 2 | 0 | +22.1% | 2 |
| latest print Q2 2024 (2024-08-01 to 2024-10-18) | 12 | +26.7% | +20.8% to +39.6% | 3 | 0 | +39.3% | 3 |
| latest print Q3 2024 (2024-10-24 to 2024-12-20) | 9 | +10.1% | -11.8% to +22.3% | 0 | 0 | +38.9% | 0 |

No date has a three-year horizon. One-year returns: -31.8% to +45.7%. Two-year return less SPY: -58.4 to -4.4 points. Deepest fall inside the two years: -45.1% to -26.7%. 2024-12-27 has no two-year horizon yet.

## 2025 and 2026 (103 dates, no two-year horizon yet)

| Horizon | Dates with it | Median total return | Range | Beat SPY |
|---|---|---|---|---|
| 2025, one year (to 2025-12-19) | 51 of 52 | +2.3% | -27.0% to +52.4% | 14 |
| 2025, six months | 52 of 52 | +7.5% | -12.2% to +58.4% | 22 |
| 2026, six months (to 2026-06-18) | 25 of 51 | -12.5% | -29.8% to +4.0% | 0 |

All 103 are CHEAP with tier BUY. None is a result for the two-year call.

## What the 2022-2026 labels suggest (hypotheses only)

| Class | Dates | Scored | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| CHEAP (every date) | 259 | 155 | +8.2% | -35.4% to +54.6% | 11 | 6 | 13 |

- **Every class of this range rests on one old profit:** 2018's $17.85, three years old in January 2022 and eight years old in 2026.
- **An age limit would not have rescued the label.** With no anchor more than five years before the current fiscal year, the 151 dates from 2024-02-01 are refused. CHEAP held on 8 of the 108 dates that stay, and on 5 of the 47 scored dates that go.
- **CHEAP was wrong on 142 of 155 dates.** The stock was no disaster, 97 of the 155 dates made money, but 144 missed the hurdle and 149 lagged SPY.
- **A label that never changes carries no information.** All 259 dates read CHEAP and BUY from $121 to $264, and all eight robustness variants agreed on each. The variants share the anchor, so their agreement says nothing about it.
- **The anchor decided it, not the signals.** On the derived $7.62 for 2019, 145 of the 155 dates turn RICH and 10 FAIR, and 132 of those RICH calls would have held. That is hindsight on one stock and no reason to change the rule.
- **Inside the constant label, price still sorted returns.** The rank correlation of price with the two-year return is -0.64 over the 155 dates and -0.75 in 2022.

  | Entry price | Scored dates | Median 2-yr total return | Cleared | Lost money |
  |---|---|---|---|---|
  | under $150 | 20 | +24.0% | 6 | 0 |
  | $150-180 | 47 | +19.1% | 5 | 9 |
  | $180-210 | 54 | +1.4% | 0 | 26 |
  | $210 and over | 34 | -4.0% | 0 | 23 |

- **All 11 dates that cleared the hurdle were bought between $120.70 and $178.51:** six from 2022-05-13 to 07-08 and five from 2024-04-25 to 09-13. None came at $180 or more.
- **2026 depends on one reading.** With 2025 kept at $2.48, the gain in it, 42 of its 47 dates from January 28 turn RICH and 5 FAIR. The 25 dates of 2026 with six months behind them had a median of -12.5%, and none beat SPY. It is too early to score either reading.

**What could be used from this, once tested elsewhere.**

- Treat CHEAP on an EPS three or more years old as "no call". The label stayed the same through a range of more than two to one in the price.
- For this stock, in these years, the price against its own recent range said more than any multiple: no entry at $180 or more cleared 15% a year. The last date, 2026-12-18, was at $156.34, inside the range where 11 of 67 dates did (under $180). That is a base rate of 16%, not a signal.
- What would end the stale anchor: a full year of profit without one gain making it, or a guide of EPS in numbers. Either replaces $17.85 the day it is filed, and the class could swing from CHEAP to RICH without any change in the price.

These are observations on one stock with overlapping two-year windows (about one and a half independent observations in the scored part). They are not evidence for a rule.

# Across 2008-2026 (hindsight)

All 990 weekly dates of the five ranges, 886 of them with a two-year horizon (to 2024-12-20). Labels only: nothing here may enter a model, a fact sheet or a rule. The tables are printed by `retro/tools/all_years_summary.py BA --tables`, and `--check` compares them.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 419 | 193 (46%) | 48% | +14.3% | -8.4 | 44% |
| FAIR | 128 | 58 (45%) | 30% | +24.4% | +8.1 | 64% |
| RICH | 339 | 191 (56%) | 52% | +14.3% | -4.8 | 44% |
| All | 886 | 442 (50%) |  | +17.4% | -3.3 | 47% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 39.20-85.82 | 52/0/0 | +1.3% | +11.8 | 12 | 42 of 52 |
| 2009 | 30.10-55.60 | 42/0/11 | +63.6% | +21.3 | 45 | 42 of 53 |
| 2010 | 57.77-75.59 | 2/24/26 | +16.4% | -12.2 | 2 | 44 of 52 |
| 2011 | 57.54-79.31 | 20/7/25 | +44.7% | +18.1 | 32 | 36 of 52 |
| 2012 | 67.24-76.99 | 49/3/0 | +79.7% | +36.3 | 52 | 49 of 52 |
| 2013 | 73.87-136.90 | 9/10/34 | +44.7% | +12.7 | 34 | 23 of 53 |
| 2014 | 120.38-141.90 | 0/23/28 | +8.5% | -4.3 | 1 | 48 of 51 |
| 2015 | 129.76-158.31 | 0/33/20 | +47.4% | +26.4 | 34 | 16 of 53 |
| 2016 | 108.63-157.81 | 5/14/33 | +172.2% | +134.1 | 52 | 5 of 52 |
| 2017 | 158.83-295.10 | 0/0/52 | +84.1% | +60.3 | 48 | 3 of 52 |
| 2018 | 304.55-386.47 | 0/9/43 | -46.0% | -67.2 | 0 | 43 of 52 |
| 2019 | 327.08-440.62 | 7/5/40 | -36.7% | -88.2 | 0 | 40 of 52 |
| 2020 | 95.01-340.49 | 36/0/17 | -12.9% | -35.7 | 3 | 20 of 53 |
| 2021 | 192.63-269.19 | 42/0/10 | -6.9% | -10.3 | 1 | 18 of 52 |
| 2022 | 120.70-225.96 | 52/0/0 | +8.1% | -24.6 | 6 | 8 of 52 |
| 2023 | 179.09-264.27 | 52/0/0 | -5.0% | -50.5 | 0 | 0 of 52 |
| 2024 | 140.19-249.00 | 51/0/0 | +20.8% | -16.4 | 5 | 5 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 401 | +3.3% | -16.0 | 31% |
| tier ACCUMULATE | 73 | +78.5% | +30.3 | 70% |
| tier WATCHLIST | 143 | +30.1% | +13.0 | 65% |
| tier AVOID | 269 | +23.6% | +5.8 | 54% |
| price below the EPP floor | 302 | +7.9% | -16.4 | 29% |
| price above the EPP floor | 584 | +23.8% | +5.7 | 56% |
| CHEAP on the highest EPS of the history | 301 | +1.3% | -17.8 | 22% |
| CHEAP on a lower EPS | 118 | +81.0% | +36.2 | 100% |
| label holds in every robustness variant | 540 | +9.2% | -11.6 | 38% |
| label changes in some variant | 346 | +26.4% | +8.2 | 60% |

In the first table, "the same call on every date" is the share that would have been right had every scored date carried that label. In the second, 2024 leaves out one date without the horizon; 2025 and 2026 have no scored date
(103 dates, all CHEAP, the last at $156.34 on 2026-12-18).

## The dates on 2018's EPS, apart from the others

From 2019-04-25 on, no guide in numbers stands and each later year is excluded, so 2018's $17.85 is current-year EPS on 400 of the 990 dates. On the other 590 the EPS is a guide's midpoint.

| Group | Dates | Scored | Median 2-yr total return | Range | Lost money | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|---|
| **On 2018's $17.85** | 400 | 296 | -3.0% | -45.2% to +103.0% | 170 | 15 | 15 | 87 (29%) |
| CHEAP | 337 | 233 | +1.2% | -35.4% to +103.0% | 110 | 15 | 15 | 24 (10%) |
| RICH | 63 | 63 | -33.1% | -45.2% to +4.8% | 60 | 0 | 0 | 63 (100%) |
| **On a guide** | 590 | 590 | +38.5% | -62.3% to +226.3% | 93 | 312 | 399 | 355 (60%) |
| CHEAP | 186 | 186 | +73.5% | -47.0% to +226.3% | 31 | 131 | 169 | 169 (91%) |
| FAIR | 128 | 128 | +24.4% | -62.3% to +193.5% | 14 | 51 | 82 | 58 (45%) |
| RICH | 276 | 276 | +25.0% | -58.4% to +197.6% | 48 | 130 | 148 | 128 (46%) |

- **CHEAP on a guide held on 169 of 186 dates, CHEAP on 2018's EPS on 24 of 233.** Pooled, the two make the 46% of the first table, which describes neither.
- The split is also a split in time: the guided dates run to April 2019, the others from there on. The stock beat SPY in most years to 2017 and in none since 2018, so part of the gap is the period and not the anchor.
- The 63 RICH dates on $17.85 (2019-04-25 to 2021-04-23) all held. There the price was high even against the best year in the history.

## What the eighteen years suggest (hypotheses only)

- **As a whole the labels were a coin toss:** 442 of 886 right. CHEAP did two points worse than calling every date CHEAP, RICH four points better than calling every date RICH. FAIR did better than its base rate (45% against 30%).
- **The quality of the EPS in use mattered more than the label.** CHEAP on an EPS below the best of the history held on all 118 dates. CHEAP on the highest EPS of the history held on 75 of 301, and 233 of those 301 stand on 2018's year.
- **The panic floor failed when its EPS was stale.** Dates below it beat SPY on 72 of 72 in 2008 and 2009 and on 15 of 230 from 2020 to 2024.
- **RICH was most wrong in the best years:** 3 of 52 right in 2017, when the stock kept rising on rising guides, and 43 of 52 in 2018, when it stopped.
- **Within a year, a lower price meant a better two-year return in all 17 years.** Across years the P/E percentile and the floor gap sort nothing (rank correlations of -0.03 and -0.06), as the EPS under them changes meaning. The proxy composite pointed the wrong way in 11 of 17 years.
- **Agreement among the variants was no sign of quality:** 43% right where all eight agree, 60% where they don't.

**What could be used from this, once tested elsewhere.**

- Check the EPS before the label: a guide or a clean year still in force gives a CHEAP that deserved attention here (91%). A year that later losses have overtaken does not (10%).
- The 118 CHEAP dates that all held (38 of 2009, 2 of 2010, 20 of 2011, 49 of 2012, 9 of 2013) share three traits: CHEAP, a guide in numbers, and an EPS below the best year. On the last built date the first trait is there and the other two are missing.
- Within any one year, patience on price paid more reliably than any signal of the model. This says nothing about which year is a good one.

One stock over eighteen years holds about nine independent two-year windows. These are leads for tests on other tickers, not evidence for a rule.
