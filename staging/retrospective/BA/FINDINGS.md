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
