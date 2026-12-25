# GD retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GD weekly dates from 2008-01-04 to 2009-12-31 (General Dynamics Corporation, NYSE: GD). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (aa0ac450f, 742fb8ea5, fa49f1566, 8337a442f). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/gd/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 51 | -12.5% | -34.5% to +37.3% | 5 | 13 | -24.5% | 18 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | -15.0% | -15.0% to -15.0% | 0 | 0 | -34.1% | 0 |
| FY07E $5.03 (2008-01-04 to 2008-01-18) | 3 | -15.0% | -16.3% to -9.0% | 0 | 2 | -33.9% | 2 |
| FY08E $5.6 (2008-01-24 to 2008-07-18) | 26 | -15.2% | -25.8% to -3.7% | 0 | 11 | -27.8% | 11 |
| FY08E $6.03 (2008-07-24 to 2008-12-26) | 23 | +15.9% | -34.5% to +37.3% | 5 | 0 | +9.7% | 5 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -15.0% | -16.3% to -9.0% | 0 | 2 | -33.9% | 2 |
| latest print Q4 2007 (2008-01-24 to 2008-04-18) | 13 | -9.1% | -16.9% to -3.7% | 0 | 9 | -28.3% | 9 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -21.2% | -25.8% to -8.0% | 0 | 2 | -23.6% | 2 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | -26.1% | -34.5% to +17.4% | 0 | 0 | -21.1% | 0 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +32.6% | +18.1% to +37.3% | 5 | 0 | +21.4% | 5 |

Three years: 0 of 52 cleared, 0 beat SPY; range -31.5% to +37.1%. One-year returns: -54.4% to +34.0%. Two-year return less SPY: -22.7 to +5.8 points. Deepest fall inside the two years: -61.6% to -40.7%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +29.7% | -5.9% to +117.9% | 24 | 7 | +19.3% | 24 |
| FY08E $6.03 (2009-01-02 to 2009-01-23) | 4 | +38.1% | +24.0% to +42.9% | 2 | 0 | +23.7% | 2 |
| FY09E $6.72 (2009-01-29 to 2009-02-27) | 5 | +48.0% | +32.8% to +80.6% | 5 | 0 | +24.9% | 5 |
| FY09E $6.05 (2009-03-06 to 2009-07-24) | 21 | +47.3% | +21.6% to +117.9% | 17 | 7 | +31.6% | 17 |
| FY09E $6.1 (2009-07-30 to 2009-10-23) | 13 | +3.3% | -5.9% to +29.7% | 0 | 0 | +10.8% | 0 |
| FY09E $6.17 (2009-10-29 to 2009-12-31) | 10 | +2.2% | -3.7% to +8.3% | 0 | 0 | +2.4% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +38.1% | +24.0% to +42.9% | 2 | 0 | +23.7% | 2 |
| latest print Q4 2008 (2009-01-29 to 2009-04-24) | 13 | +73.1% | +32.8% to +117.9% | 13 | 7 | +52.0% | 13 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +37.7% | +21.6% to +51.3% | 9 | 0 | +23.6% | 9 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +3.3% | -5.9% to +29.7% | 0 | 0 | +10.8% | 0 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +2.2% | -3.7% to +8.3% | 0 | 0 | +2.4% | 0 |

Three years: 9 of 53 cleared, 5 beat SPY; range +2.3% to +108.1%. One-year returns: -3.2% to +106.2%. Two-year return less SPY: -23.5 to +33.7 points. Deepest fall inside the two years: -40.7% to -29.0%.

## What the labels suggest (hypotheses only)

- **CHEAP on every date was mostly wrong: it held on 42 of 105.** Only 29 dates cleared the hurdle, all between 2008-11-21 and 2009-07-24; the other 13 lost money but less than SPY. The BUY tier did no better (42 of 104).
- **The stock rarely beat the index.** It did on 20 of 105 dates over two years: 13 to early May 2008 and 7 in March and April 2009. A buyer of the lows earned a good return, but SPY earned about as much or more.
- **The distance to the panic floor ordered the dates; the class could not.** At 30% or more under the floor 25 of 26 dates cleared the hurdle (median +48%); from 15% to 30% under it 4 of 35 (+16%); closer than
  that 0 of 44. The rank correlation of the gap with the two-year return is -0.93. The price alone gives -0.95, so this is mostly one crash seen twice, and with the return over SPY the gap has none (+0.12).
- **The low multiple stayed low.** On all 105 dates the price two years later was closer to the BEAR scenario than to any other, although earnings guides held near $6. A CHEAP that rests on a return to the ten-year median P/E
  (about 16x) needed something these inputs did not show.
- **The signals pointed the wrong way for the return and the right way against SPY** (rank correlation of the proxy composite -0.49 and +0.49): highest in early 2008, lowest at the end of 2009.
- **From 2009-07-30 the call failed on all 23 dates** ($55-69, -6% to +30%). By then operating earnings had stopped growing and the margin was falling, while the model's multiple was still near its lowest decile.

**What could be used from this, once tested elsewhere.**

- Treat a CHEAP on a defense stock as weak until the price is well under the panic floor: here only the dates 30% or more below it paid.
- When the P/E is low and earnings growth is turning negative, don't count on the ten-year median multiple; test the position at today's multiple first.
- Ask what the index offers at the same moment: the best GD dates were also the index's best.

These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# GD 2010-2013 (hindsight)

The 209 GD dates from 2010-01-08 to 2013-12-31. **Labels and hypotheses,** as above. Scored on 2026-12-25, only after the point-in-time build, the README part and the firewall result were committed and pushed (ac7cb42a7,
f3db60410, 762632991). Every date has all its horizons. The tables come from `retro/generators/gd/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +4.4% | -8.6% to +20.9% | 0 | 0 | +0.6% | 0 |
| FY09E $6.17 (2010-01-08 to 2010-01-22) | 3 | +4.4% | +2.4% to +13.4% | 0 | 0 | -1.0% | 0 |
| FY10E $6.45 (2010-01-28 to 2010-07-23) | 26 | +2.3% | -8.6% to +18.0% | 0 | 0 | -1.3% | 0 |
| FY10E $6.62 (2010-07-29 to 2010-10-22) | 13 | +10.9% | +4.6% to +20.9% | 0 | 0 | +6.5% | 0 |
| FY10E $6.72 (2010-10-28 to 2010-12-31) | 10 | +2.9% | +1.7% to +5.2% | 0 | 0 | -1.2% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +4.4% | +2.4% to +13.4% | 0 | 0 | -1.0% | 0 |
| latest print Q4 2009 (2010-01-28 to 2010-04-23) | 13 | +2.1% | -7.2% to +11.1% | 0 | 0 | -7.8% | 0 |
| latest print Q1 2010 (2010-04-29 to 2010-07-23) | 13 | +2.3% | -8.6% to +18.0% | 0 | 0 | +2.6% | 0 |
| latest print Q2 2010 (2010-07-29 to 2010-10-22) | 13 | +10.9% | +4.6% to +20.9% | 0 | 0 | +6.5% | 0 |
| latest print Q3 2010 (2010-10-28 to 2010-12-31) | 10 | +2.9% | +1.7% to +5.2% | 0 | 0 | -1.2% | 0 |

Three years: 1 of 52 cleared, 0 beat SPY; range -7.3% to +54.8%. One-year returns: -9.4% to +32.2%. Two-year return less SPY: -28.9 to -11.8 points. Deepest fall inside the two years: -29.2% to -28.7%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +19.1% | -10.0% to +64.5% | 23 | 7 | -2.0% | 23 |
| FY10E $6.72 (2011-01-07 to 2011-01-21) | 3 | +2.9% | +2.2% to +5.8% | 0 | 0 | -6.6% | 0 |
| FY11E $7.05 (2011-01-27 to 2011-07-22) | 26 | +6.5% | -10.0% to +24.8% | 0 | 0 | -9.2% | 0 |
| FY11E $7.17 (2011-07-28 to 2011-12-30) | 23 | +46.7% | +32.8% to +64.5% | 23 | 7 | +19.6% | 23 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +2.9% | +2.2% to +5.8% | 0 | 0 | -6.6% | 0 |
| latest print Q4 2010 (2011-01-27 to 2011-04-21) | 13 | -4.0% | -10.0% to +0.4% | 0 | 0 | -11.6% | 0 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +13.1% | +6.5% to +24.8% | 0 | 0 | -5.3% | 0 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +48.3% | +32.8% to +64.5% | 13 | 7 | +20.4% | 13 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +46.4% | +39.0% to +56.8% | 10 | 0 | +19.6% | 10 |

Three years: 40 of 52 cleared, 45 beat SPY; range +39.0% to +147.4%. One-year returns: -11.1% to +21.8%. Two-year return less SPY: -28.5 to +9.4 points. Deepest fall inside the two years: -28.7% to -16.4%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +88.5% | +37.6% to +137.0% | 52 | 49 | +52.6% | 52 |
| FY11E $7.17 (2012-01-06 to 2012-01-20) | 3 | +40.5% | +37.6% to +45.9% | 3 | 0 | +13.7% | 3 |
| FY12E $6.94 (2012-01-26 to 2012-04-20) | 13 | +56.1% | +43.5% to +62.6% | 13 | 13 | +18.5% | 13 |
| FY12E $7.15 (2012-04-26 to 2012-07-20) | 13 | +87.1% | +69.1% to +95.9% | 13 | 13 | +48.1% | 13 |
| FY12E $7.05 (2012-07-26 to 2012-12-28) | 23 | +99.9% | +86.8% to +137.0% | 23 | 23 | +61.5% | 23 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +40.5% | +37.6% to +45.9% | 3 | 0 | +13.7% | 3 |
| latest print Q4 2011 (2012-01-26 to 2012-04-20) | 13 | +56.1% | +43.5% to +62.6% | 13 | 13 | +18.5% | 13 |
| latest print Q1 2012 (2012-04-26 to 2012-07-20) | 13 | +87.1% | +69.1% to +95.9% | 13 | 13 | +48.1% | 13 |
| latest print Q2 2012 (2012-07-26 to 2012-10-19) | 13 | +93.4% | +86.8% to +102.5% | 13 | 13 | +59.7% | 13 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +122.9% | +102.8% to +137.0% | 10 | 10 | +73.1% | 10 |

Three years: 52 of 52 cleared, 52 beat SPY; range +94.4% to +150.2%. One-year returns: -4.2% to +46.3%. Two-year return less SPY: -6.4 to +82.1 points. Deepest fall inside the two years: -16.4% to -10.1%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-18) | 3 | +102.2% | +100.6% to +103.5% | 3 | 3 | +69.6% | 3 |
| class RICH, legacy tier BUY (2013-01-24 to 2013-09-06) | 30 | +93.5% | +72.0% to +118.3% | 30 | 30 | +72.0% | 0 |
| class FAIR, legacy tier BUY (2013-04-25 to 2013-04-25) | 1 | +89.0% | +89.0% to +89.0% | 1 | 1 | +75.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-08-02 to 2013-12-13) | 16 | +67.7% | +58.4% to +78.0% | 16 | 16 | +58.7% | 0 |
| class RICH, legacy tier WATCHLIST (2013-12-20 to 2013-12-31) | 3 | +51.9% | +51.1% to +52.6% | 3 | 3 | +48.4% | 0 |
| FY12E $7.05 (2013-01-04 to 2013-01-18) | 3 | +102.2% | +100.6% to +103.5% | 3 | 3 | +69.6% | 3 |
| FY13E $6.65 (2013-01-24 to 2013-12-31) | 50 | +82.9% | +51.1% to +118.3% | 50 | 50 | +65.9% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +102.2% | +100.6% to +103.5% | 3 | 3 | +69.6% | 3 |
| latest print Q4 2012 (2013-01-24 to 2013-04-19) | 13 | +103.2% | +95.8% to +118.3% | 13 | 13 | +83.1% | 0 |
| latest print Q1 2013 (2013-04-25 to 2013-07-19) | 13 | +88.1% | +82.0% to +96.8% | 13 | 13 | +69.4% | 0 |
| latest print Q2 2013 (2013-07-25 to 2013-10-18) | 13 | +72.0% | +62.0% to +87.0% | 13 | 13 | +59.2% | 0 |
| latest print Q3 2013 (2013-10-24 to 2013-12-31) | 11 | +64.1% | +51.1% to +76.4% | 11 | 11 | +55.3% | 0 |

Three years: 53 of 53 cleared, 53 beat SPY; range +76.7% to +115.5%. One-year returns: +35.7% to +66.2%. Two-year return less SPY: +35.2 to +75.4 points. Deepest fall inside the two years: -11.9% to -9.0%.

## What the labels of 2010-2013 suggest (hypotheses only)

- **The class was right half the time when CHEAP and never when RICH.** CHEAP held on 78 of 159 dates (median two-year return +24.6%). All 49 RICH dates cleared the hurdle and beat SPY (median +82.1%, 53 points over SPY).
  RICH here was the model's worst call: it left the stock in January 2013, before most of its rise.
- **The RICH call came from one quarter.** The Q4 2012 sales fell 11.7%, and the frozen rule carried that forward as BASE growth. The next prints showed -2.3%, -0.1% and -1.7%. The legacy tier, which looks only at the bear and bull
  prices, stayed at BUY on 30 of the 49 dates and at ACCUMULATE on 16, and those dates paid too.
- **CHEAP needed time.** No date from January 2010 to July 2011 cleared two years' hurdle or beat SPY (0 of 81), at P/Es of 9 to 12. Every date from 2011-07-28 did clear it (128 of 128), and from 2012-01-26 every date beat SPY.
  The same class at nearly the same multiple gave -10% and +137%.
- **The distance to the panic floor did not order these dates,** unlike 2008-2009. At 25% or more under it 23 of 40 cleared; from 15% to 25% under it 0 of 49; at the floor or above it 77 of 77 from -5% up. The rank
  correlation of the gap with the two-year return is +0.55 (it was -0.93 before).
- **Weaker numbers came before better returns:** rank correlation of the proxy composite with the two-year return -0.60 (-0.68 among the CHEAP dates). The worst prints, those of 2012, came just before the best returns.
- **The write-off was no sell signal.** From the Q4 2012 release on, with the $2.0B impairment and the loss, the 13 dates to April 2013 returned +96% to +118%.

**What could be used from this, once tested elsewhere.**

- When RICH rests on one quarter's sales growth and the P/E is still in its lower third, check it against the growth the company expects by group before acting: here that comparison would have taken 10 dates out of RICH.
- When class and legacy tier disagree (RICH with BUY), treat it as "no call", not as a reason to sell.
- A cheap defense stock with falling backlog can stay dead money for two years. The turn came with new lows in price (October 2011), not with better orders.
- A kitchen-sink quarter under a new chief executive, with an EPS guide that still holds near the old level, deserves a second look rather than an exit.

One stock, one rise of the whole market and of defense stocks, overlapping two-year windows: about two independent observations. Not evidence for a rule.

# GD 2014-2017 (hindsight)

The 208 GD dates from 2014-01-10 to 2017-12-29. **Labels and hypotheses,** as above. Scored on 2026-12-25, only after the point-in-time build, the README part and the firewall result were committed and pushed (329352b49,
93f9d1c1c, 1f06e8d25). Every date has all its horizons. The tables come from `retro/generators/gd/findings_tables.py 2014,2015,2016,2017`. "Call held" for RICH: the date should miss the hurdle and not beat SPY.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-02-07) | 5 | +37.2% | +29.6% to +42.3% | 4 | 5 | +38.5% | 0 |
| class RICH, legacy tier AVOID (2014-02-14 to 2014-12-26) | 46 | +27.3% | +12.4% to +33.2% | 3 | 46 | +17.7% | 0 |
| FY13E $6.65 (2014-01-10 to 2014-01-17) | 2 | +42.3% | +37.5% to +42.3% | 2 | 2 | +48.2% | 0 |
| FY14E $7.03 (2014-01-23 to 2014-12-26) | 49 | +27.4% | +12.4% to +37.2% | 5 | 49 | +18.7% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | +42.3% | +37.5% to +42.3% | 2 | 2 | +48.2% | 0 |
| latest print Q4 2013 (2014-01-23 to 2014-04-17) | 13 | +29.6% | +23.4% to +37.2% | 2 | 13 | +30.4% | 0 |
| latest print Q1 2014 (2014-04-24 to 2014-07-18) | 13 | +25.7% | +17.8% to +32.7% | 2 | 13 | +19.7% | 0 |
| latest print Q2 2014 (2014-07-24 to 2014-10-17) | 13 | +28.5% | +21.8% to +33.2% | 1 | 13 | +14.3% | 0 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | +23.3% | +12.4% to +30.6% | 0 | 10 | +1.4% | 0 |

Three years: 43 of 51 cleared, 51 beat SPY; range +43.9% to +93.9%. One-year returns: -0.3% to +48.7%. Two-year return less SPY: +2.8 to +33.7 points. Deepest fall inside the two years: -19.0% to -15.1%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +43.9% | +28.8% to +55.0% | 49 | 53 | +19.5% | 0 |
| FY14E $7.03 (2015-01-02 to 2015-01-23) | 4 | +30.8% | +28.8% to +31.5% | 0 | 4 | +5.8% | 0 |
| FY15E $7.83 (2015-01-29 to 2015-07-24) | 26 | +43.9% | +35.6% to +49.3% | 26 | 26 | +18.1% | 0 |
| FY15E $8.75 (2015-07-30 to 2015-12-31) | 23 | +46.0% | +35.8% to +55.0% | 23 | 23 | +32.3% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +30.8% | +28.8% to +31.5% | 0 | 4 | +5.8% | 0 |
| latest print Q4 2014 (2015-01-29 to 2015-04-24) | 13 | +42.5% | +35.6% to +49.3% | 13 | 13 | +16.0% | 0 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +43.9% | +38.7% to +49.0% | 13 | 13 | +19.2% | 0 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +46.0% | +35.8% to +55.0% | 13 | 13 | +29.2% | 0 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +46.8% | +40.9% to +52.7% | 10 | 10 | +37.1% | 0 |

Three years: 21 of 53 cleared, 27 beat SPY; range +13.1% to +75.9%. One-year returns: -8.6% to +29.7%. Two-year return less SPY: +11.0 to +31.4 points. Deepest fall inside the two years: -19.0% to -9.6%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 46 | +39.4% | -10.2% to +74.4% | 30 | 26 | +43.1% | 16 |
| class RICH, legacy tier WATCHLIST (2016-01-15 to 2016-04-01) | 6 | +71.8% | +65.9% to +80.8% | 6 | 6 | +56.6% | 0 |
| FY15E $8.75 (2016-01-08 to 2016-01-22) | 3 | +69.8% | +62.0% to +71.6% | 3 | 3 | +56.6% | 0 |
| FY16E $9.08 (2016-01-28 to 2016-07-22) | 26 | +62.2% | +36.0% to +80.8% | 26 | 26 | +48.7% | 0 |
| FY16E $9.7 (2016-07-28 to 2016-12-30) | 23 | +31.1% | -10.2% to +39.6% | 7 | 3 | +34.3% | 16 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +69.8% | +62.0% to +71.6% | 3 | 3 | +56.6% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-22) | 13 | +69.8% | +62.2% to +80.8% | 13 | 13 | +50.0% | 0 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +44.6% | +36.0% to +50.0% | 13 | 13 | +46.2% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +34.4% | +30.1% to +39.6% | 7 | 3 | +35.7% | 6 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +7.6% | -10.2% to +22.7% | 0 | 0 | +17.6% | 10 |

Three years: 0 of 52 cleared, 0 beat SPY; range +5.7% to +41.7%. One-year returns: +15.3% to +50.2%. Two-year return less SPY: -22.6 to +42.8 points. Deepest fall inside the two years: -35.5% to -8.7%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -5.7% | -17.5% to +1.7% | 0 | 0 | -10.4% | 52 |
| FY16E $9.7 (2017-01-06 to 2017-01-20) | 3 | -4.0% | -7.2% to -1.5% | 0 | 0 | +11.1% | 3 |
| FY17E $9.87 (2017-01-27 to 2017-07-21) | 26 | -5.8% | -17.5% to -2.4% | 0 | 0 | -2.4% | 26 |
| FY17E $9.72 (2017-07-27 to 2017-12-29) | 23 | -5.2% | -14.9% to +1.7% | 0 | 0 | -12.3% | 23 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | -4.0% | -7.2% to -1.5% | 0 | 0 | +11.1% | 3 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | -5.3% | -9.2% to -2.4% | 0 | 0 | +0.4% | 13 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | -7.8% | -17.5% to -3.9% | 0 | 0 | -10.4% | 13 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | -4.0% | -14.9% to +1.7% | 0 | 0 | -11.0% | 13 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | -6.1% | -11.2% to -1.6% | 0 | 0 | -12.7% | 10 |

Three years: 0 of 52 cleared, 0 beat SPY; range -33.1% to +8.8%. One-year returns: -23.9% to +24.0%. Two-year return less SPY: -36.5 to -22.5 points. Deepest fall inside the two years: -35.5% on every date.

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH on every date was wrong for 31 months and right for the last 15.** It held on none of the 135 dates to 2016-08-05 (median two-year return +40.6%, 15.6 points over SPY), on 4 of the 9 to 2016-10-07, and on all 64
  from 2016-10-14 (median -5.1%, 28.4 points behind SPY). Together with 2013, a seller at the first RICH in January 2013 sat out three and a half years of gains.
- **One label cannot rank 208 dates that all carry it.** What did order them is how far RICH the date was: rank correlation with the two-year return -0.72 for the P/E and for the gap to the panic floor, +0.66 for the adjusted gap
  (+0.85 with the return over SPY). Within 75% of the floor 6 of 50 calls held, at double the floor or more 56 of 82.
- **The same high multiple meant two things.** At a P/E of 18 or more, the 25 dates from September 2014 to July 2015 returned a median +29.5% and beat SPY; the 55 dates from December 2016 on returned -5.7% and trailed it by 29 points. In the first
  group EPS then rose from $7.03 to $9.08 in sixteen months; in the second the anchor hardly moved ($9.70 to $9.87). The multiple alone does not separate them.
- **A price above the bull case was a real warning only late.** Ratio B is infinite on 72 dates: 17 of them, to July 2015, still returned a median +28.9%; the 55 from December 2016 all held.
- **The legacy tier was no better than the class.** The 11 WATCHLIST dates returned +30% to +81% and all but one cleared the hurdle; AVOID held on 68 of 197.
- **The dashboard said little about the return** (rank correlation of the proxy composite +0.05; +0.44 with the return over SPY). Sales growth scored BEAR throughout, while margins and buybacks carried EPS.
- **The 2017 revenue standard was a clue in plain sight.** On the new basis 2016 earned $8.64, not $9.87, so in January 2017 the stock stood at 21x the comparable figure. The class was RICH either way.

**What could be used from this, once tested elsewhere.**

- Don't sell a stock for RICH alone while its EPS is still growing by double digits and the company raises its guide. Wait for growth to stall: a high P/E with flat EPS is the combination that paid here.
- Read how far RICH a date is, not only the word: less than 75% above the panic floor it was noise, at double the floor or more it held two times in three.
- When a ten-year median P/E rests on a crash, test the call with a window that leaves the crash years out before acting on it. Here even three and five years said RICH, so a longer list of windows alone would not have helped.
- When a company restates last year for a new accounting rule, compute the P/E on the restated figure the same day.

One stock, one re-rating of defense shares and one fall in late 2018, overlapping two-year windows: about two independent observations. Not evidence for a rule.

# GD 2018-2021 (hindsight)

Labels for the 209 dates from 2018-01-05 to 2021-12-31, scored on 2026-12-25, only after the point-in-time models, the README part and the firewall result were committed and pushed (c6ae76957, 1a45fa2c8).
Every date has its 6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/gd/findings_tables.py 2018,2019,2020,2021`. They are hypotheses, never inputs.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-10-19) | 42 | -21.0% | -47.7% to -8.3% | 0 | 0 | -17.0% | 42 |
| class FAIR, legacy tier WATCHLIST (2018-10-25 to 2018-11-23) | 3 | -12.7% | -18.4% to -11.2% | 0 | 0 | -12.3% | 0 |
| class RICH, legacy tier WATCHLIST (2018-11-09 to 2018-11-30) | 3 | -14.7% | -15.8% to -11.9% | 0 | 0 | -16.3% | 3 |
| class FAIR, legacy tier ACCUMULATE (2018-12-07 to 2018-12-14) | 2 | -3.6% | -4.3% to -3.6% | 0 | 0 | -9.2% | 0 |
| class CHEAP, legacy tier BUY (2018-12-21 to 2018-12-28) | 2 | +5.0% | +1.1% to +5.0% | 0 | 0 | +0.3% | 0 |
| FY17E $9.72 (2018-01-05 to 2018-01-19) | 3 | -9.3% | -11.1% to -8.3% | 0 | 0 | -15.1% | 3 |
| FY18E $9.95 (2018-01-25 to 2018-12-28) | 49 | -18.4% | -47.7% to +5.0% | 0 | 0 | -16.3% | 42 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -9.3% | -11.1% to -8.3% | 0 | 0 | -15.1% | 3 |
| latest print Q4 2017 (2018-01-25 to 2018-04-20) | 13 | -31.4% | -47.7% to -8.3% | 0 | 0 | -20.0% | 13 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | -21.7% | -35.2% to -13.2% | 0 | 0 | -14.9% | 13 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | -20.2% | -28.4% to -14.1% | 0 | 0 | -17.4% | 13 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | -11.2% | -18.4% to +5.0% | 0 | 0 | -10.4% | 3 |

Three years: 0 of 52 cleared, 0 beat SPY; range -27.0% to +43.7%. One-year returns: -26.1% to +21.2%. Two-year return less SPY: -53.7 to -30.1 points. Deepest fall inside the two years: -52.8% to -35.5%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-07-19) | 5 | +6.6% | -2.2% to +8.6% | 0 | 0 | -11.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-01-25) | 3 | -4.1% | -5.6% to -2.3% | 0 | 0 | -11.8% | 0 |
| class CHEAP, legacy tier BUY (2019-01-31 to 2019-06-21) | 21 | +11.6% | -9.4% to +23.5% | 0 | 0 | -12.3% | 0 |
| class RICH, legacy tier AVOID (2019-07-25 to 2019-12-06) | 18 | +12.7% | +7.0% to +23.6% | 0 | 0 | -5.6% | 18 |
| class RICH, legacy tier WATCHLIST (2019-10-24 to 2019-12-27) | 5 | +18.7% | +16.5% to +25.1% | 0 | 0 | +3.3% | 5 |
| FY18E $9.95 (2019-01-04 to 2019-01-25) | 4 | -2.3% | -5.6% to -2.2% | 0 | 0 | -8.8% | 0 |
| FY19E $11.2 (2019-01-31 to 2019-12-27) | 48 | +12.5% | -9.4% to +25.1% | 0 | 0 | -9.7% | 23 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -2.3% | -5.6% to -2.2% | 0 | 0 | -8.8% | 0 |
| latest print Q4 2018 (2019-01-31 to 2019-04-18) | 12 | +9.1% | -9.4% to +13.4% | 0 | 0 | -13.6% | 0 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +13.4% | +4.9% to +23.5% | 0 | 0 | -10.3% | 0 |
| latest print Q2 2019 (2019-07-25 to 2019-10-18) | 13 | +12.5% | +7.0% to +23.6% | 0 | 0 | -9.2% | 13 |
| latest print Q3 2019 (2019-10-24 to 2019-12-27) | 10 | +16.5% | +11.9% to +25.1% | 0 | 0 | +0.7% | 10 |

Three years: 0 of 52 cleared, 13 beat SPY; range +23.7% to +51.4%. One-year returns: -28.8% to +16.7%. Two-year return less SPY: -54.5 to -28.9 points. Deepest fall inside the two years: -44.7% to -43.7%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2020-01-03 to 2020-01-30) | 3 | +22.3% | +20.1% to +22.5% | 0 | 0 | +5.3% | 3 |
| class RICH, legacy tier AVOID (2020-01-17 to 2020-02-21) | 5 | +18.5% | +16.8% to +22.2% | 0 | 0 | +3.5% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-28 to 2020-02-28) | 1 | +52.6% | +52.6% to +52.6% | 1 | 1 | +22.9% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-03-06 to 2020-03-06) | 1 | +56.1% | +56.1% to +56.1% | 1 | 1 | +21.1% | 1 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-11-06) | 20 | +80.0% | +57.8% to +110.0% | 20 | 20 | +56.6% | 20 |
| class RICH, legacy tier BUY (2020-05-29 to 2020-12-31) | 19 | +60.6% | +49.3% to +73.8% | 19 | 19 | +44.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-06-05 to 2020-08-14) | 3 | +47.6% | +39.0% to +58.1% | 3 | 3 | +34.0% | 0 |
| class FAIR, legacy tier BUY (2020-09-11 to 2020-09-11) | 1 | +65.9% | +65.9% to +65.9% | 1 | 1 | +50.2% | 0 |
| FY19E $11.2 (2020-01-03 to 2020-01-24) | 4 | +22.2% | +16.8% to +22.3% | 0 | 0 | +4.5% | 4 |
| FY20E $12 (2020-01-30 to 2020-12-31) | 49 | +65.7% | +17.2% to +110.0% | 45 | 45 | +48.4% | 26 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +22.2% | +16.8% to +22.3% | 0 | 0 | +4.5% | 4 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +73.0% | +17.2% to +110.0% | 9 | 9 | +42.4% | 13 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +58.6% | +39.0% to +88.2% | 13 | 13 | +44.3% | 5 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +62.3% | +54.5% to +79.3% | 13 | 13 | +50.2% | 6 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +73.2% | +67.2% to +98.3% | 10 | 10 | +51.8% | 2 |

Three years: 40 of 53 cleared, 51 beat SPY; range +31.0% to +105.4%. One-year returns: -16.6% to +59.7%. Two-year return less SPY: -31.6 to +76.8 points. Deepest fall inside the two years: -43.7% to -15.3%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-01-22) | 3 | +62.5% | +58.8% to +71.0% | 3 | 3 | +52.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-01-28 to 2021-01-28) | 1 | +57.7% | +57.7% to +57.7% | 1 | 1 | +54.7% | 0 |
| class RICH, legacy tier WATCHLIST (2021-02-05 to 2021-02-26) | 2 | +52.0% | +47.9% to +52.0% | 2 | 2 | +46.8% | 0 |
| class RICH, legacy tier AVOID (2021-02-12 to 2021-12-31) | 46 | +20.0% | +13.1% to +48.7% | 4 | 46 | +18.6% | 0 |
| FY20E $12 (2021-01-08 to 2021-01-22) | 3 | +62.5% | +58.8% to +71.0% | 3 | 3 | +52.1% | 0 |
| FY21E $11 (2021-01-28 to 2021-12-31) | 49 | +21.7% | +13.1% to +57.7% | 7 | 49 | +18.7% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +62.5% | +58.8% to +71.0% | 3 | 3 | +52.1% | 0 |
| latest print Q4 2020 (2021-01-28 to 2021-04-23) | 13 | +31.6% | +26.0% to +57.7% | 6 | 13 | +32.6% | 0 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +17.1% | +13.1% to +22.7% | 0 | 13 | +20.9% | 0 |
| latest print Q2 2021 (2021-07-29 to 2021-10-22) | 13 | +17.0% | +13.1% to +21.7% | 0 | 13 | +15.0% | 0 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | +29.4% | +22.6% to +33.4% | 1 | 10 | +13.3% | 0 |

Three years: 44 of 52 cleared, 52 beat SPY; range +33.9% to +86.2%. One-year returns: +8.7% to +46.6%. Two-year return less SPY: +9.0 to +66.1 points. Deepest fall inside the two years: -20.2% to -15.3%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **The class as a whole did not work: 98 of 209 calls held.** The median two-year return was +17.0% on the 150 RICH dates and +17.4% on the 49 CHEAP ones. Inside each label the outcome depended on what had set it.
- **RICH far above the floor held every time.** On the 45 dates with the price at least 100% above the panic floor (2018) the median was -20.2%, and all of them trailed SPY.
- **RICH near the floor failed every time.** The 25 RICH dates from 2020-05-29 to 2021-01-22 rest on the adjusted gap alone (between -0.5 and -0.9, the limit is -0.5), with the P/E at 12-14x. They returned a median +59.0%, 40 points over SPY.
- **CHEAP made by the purchase of CSRA failed every time.** The 25 CHEAP dates from 2019-01-31 to 07-19 returned a median +10.3%, 35 points behind SPY. Their BASE carried bought sales forward at 26-28% a year. On the pro forma growth all 28
  CHEAP dates from 2018-10-25 to 2019-07-19 and all 8 FAIR ones would have had a lower class.
- **CHEAP made by a low multiple held every time.** The 21 CHEAP dates of 2020 returned a median +79.3%.
- **In 2020 the legacy tier read better than the class.** The 22 dates that were RICH with a BUY tier returned a median +61.5%, and none fell short of the hurdle. In 2019 the same tier was as wrong as the class.
- **2021 was a half miss.** RICH from 2021-01-28 on returned a median +21.7%, below the hurdle on 42 of 49 dates, but ahead of a weak SPY on all of them, so no call counts as held.
- **What ordered the dates was the price against its own past:** rank correlation with the two-year return -0.83 for the gap to the panic floor and -0.80 for the P/E, against +0.32 for the adjusted gap. The dashboard ranked them the wrong
  way (-0.61): signals were at their best before the falls and at their worst in 2020.

**What could be used from this, once tested elsewhere.**

- After a large purchase, read growth on the pro forma note of the 10-Q before trusting a CHEAP. The figure was public on the day of each print.
- Take RICH as a sell signal only when Ratio B or the distance from the floor says so too. RICH on the adjusted gap alone, within 20% of the floor, was a buying chance here.
- When class and tier disagree near the floor, look at the price against the floor first: at or below it, 20 of 20 dates cleared the hurdle.
- A falling quarter in a shock (sales down 3% to 6%) says little about two years ahead when the backlog grows by more than 20%, as it did in 2020.

One stock, one fall from a peak multiple and one pandemic low, with overlapping two-year windows: about two or three independent observations. Not evidence for a rule.

# GD 2022-2026 (hindsight)

Labels for the 259 dates from 2022-01-07 to 2026-12-18, scored on 2026-12-25 (last close used: 2026-12-24), only after the point-in-time models, the README part and the firewall result were committed and pushed (2e2116a93, a751c8d44).
155 dates have a two-year horizon (to 2024-12-20), 103 a three-year one; 52 more have one year. The tables come from `retro/generators/gd/findings_tables.py 2022,2023,2024,2025,2026`. They are hypotheses, never inputs.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +29.6% | +10.5% to +47.4% | 19 | 20 | +12.8% | 17 |
| FY21E $11 (2022-01-07 to 2022-01-21) | 3 | +24.5% | +23.8% to +25.7% | 0 | 3 | +7.6% | 0 |
| FY22E $11.6 (2022-01-27 to 2022-12-30) | 49 | +29.7% | +10.5% to +47.4% | 19 | 17 | +12.9% | 17 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +24.5% | +23.8% to +25.7% | 0 | 3 | +7.6% | 0 |
| latest print Q4 2021 (2022-01-27 to 2022-04-22) | 13 | +24.9% | +16.2% to +31.9% | 0 | 11 | +0.8% | 2 |
| latest print Q1 2022 (2022-04-28 to 2022-07-22) | 13 | +35.9% | +22.3% to +45.5% | 10 | 5 | +14.5% | 2 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +34.8% | +26.7% to +47.4% | 8 | 1 | +16.9% | 4 |
| latest print Q3 2022 (2022-10-27 to 2022-12-30) | 10 | +15.1% | +10.5% to +33.6% | 1 | 0 | +15.2% | 9 |

Three years (52 of 52 dates): 4 cleared, 1 beat SPY; range +8.8% to +68.5%. One-year returns: -9.4% to +19.4%. Two-year return less SPY: -48.9 to +21.3 points. Deepest fall inside the two years: -20.2% to -17.9%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 36 | +33.7% | +7.5% to +50.6% | 19 | 2 | +23.3% | 17 |
| class RICH, legacy tier WATCHLIST (2023-05-12 to 2023-10-06) | 16 | +48.0% | +36.9% to +62.1% | 16 | 5 | +29.9% | 0 |
| FY22E $11.6 (2023-01-06 to 2023-01-20) | 3 | +14.2% | +8.3% to +19.3% | 0 | 0 | +19.1% | 3 |
| FY23E $12.2 (2023-01-26 to 2023-12-29) | 49 | +39.3% | +7.5% to +62.1% | 35 | 7 | +25.7% | 14 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +14.2% | +8.3% to +19.3% | 0 | 0 | +19.1% | 3 |
| latest print Q4 2022 (2023-01-26 to 2023-04-21) | 13 | +21.6% | +7.5% to +28.0% | 0 | 0 | +24.5% | 13 |
| latest print Q1 2023 (2023-04-27 to 2023-07-21) | 13 | +38.2% | +31.3% to +46.8% | 12 | 2 | +31.7% | 1 |
| latest print Q2 2023 (2023-07-27 to 2023-10-20) | 13 | +48.4% | +42.3% to +62.1% | 13 | 5 | +26.4% | 0 |
| latest print Q3 2023 (2023-10-26 to 2023-12-29) | 10 | +41.1% | +35.5% to +50.6% | 10 | 0 | +17.7% | 0 |

Three years (51 of 52 dates): 47 cleared, 9 beat SPY; range +44.1% to +85.0%. One-year returns: +4.4% to +48.6%. Two-year return less SPY: -48.7 to +4.6 points. Deepest fall inside the two years: -23.0% to -17.8%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +30.4% | +13.8% to +52.0% | 20 | 8 | +16.0% | 29 |
| FY23E $12.2 (2024-01-05 to 2024-01-19) | 3 | +46.2% | +44.6% to +52.0% | 3 | 1 | +18.2% | 0 |
| FY24E $12 (2024-01-25 to 2024-12-20) | 48 | +27.5% | +13.8% to +46.1% | 17 | 7 | +15.5% | 29 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +46.2% | +44.6% to +52.0% | 3 | 1 | +18.2% | 0 |
| latest print Q4 2023 (2024-01-25 to 2024-04-19) | 13 | +32.0% | +20.5% to +41.0% | 6 | 2 | +14.2% | 6 |
| latest print Q1 2024 (2024-04-25 to 2024-07-19) | 13 | +21.3% | +14.1% to +36.9% | 2 | 0 | +13.6% | 11 |
| latest print Q2 2024 (2024-07-25 to 2024-10-18) | 13 | +26.9% | +13.8% to +37.9% | 5 | 0 | +17.5% | 8 |
| latest print Q3 2024 (2024-10-24 to 2024-12-20) | 9 | +31.3% | +18.3% to +46.1% | 4 | 5 | +24.6% | 4 |

Three years: none yet. One-year returns: -13.4% to +31.0%. Two-year return less SPY: -30.6 to +26.9 points. Deepest fall inside the two years: -23.0% to -17.5%.

## 2025 and 2026: no two-year horizon yet

| Class, one-year view (2024-12-27 to 2025-12-19) | Dates | Median 1-yr total return | Median less SPY | Beat SPY |
|---|---|---|---|---|
| CHEAP | 3 | +46.2% | +30.9 points | 3 |
| FAIR | 3 | +43.7% | +27.0 points | 3 |
| RICH | 46 | +24.5% | +1.2 points | 26 |

The dates from 2025-12-26 on have six months at most.

## What the labels of 2022-2026 suggest (hypotheses only)

- **RICH throughout, and right less than half the time: 63 of 155 calls held.** The median two-year return was +31.7%, just under the hurdle of 32.2%. RICH was right about the market in part (120 of 155 dates trailed SPY) and wrong about the stock: no two-year return was negative.
- **The weakest RICH dates failed every time.** The 16 scored dates that rest on the adjusted gap alone (2023-05-12 to 10-06, Ratio B under 1.75) returned a median +46.4% and all cleared the hurdle. The 139 with Ratio B behind them returned +29.8%, and 58 cleared it.
- **The price against its own past ordered the dates again:** rank correlation with the two-year return -0.57 for the gap to the floor, -0.56 for Ratio B and -0.46 for the P/E percentile, against +0.20 for the adjusted gap and +0.08 for the dashboard.
- **With the P/E at or above the 95th percentile** (76 dates) the median was +26.2% and 9 beat SPY; at or below the 75th (19 dates) it was +39.3% and 17 cleared the hurdle.
- **The six dates of early 2025 that were not RICH** returned 39% to 47% in one year, 11 to 33 points over SPY. Six dates in ten weeks are one observation.
- **Why RICH missed:** earnings went from $11.55 to $15.45 a share and the multiple stayed near its high instead of falling back to a ten-year median that itself rose from 15x to 18x.

One stock in one long rise, with overlapping windows: about one and a half independent observations. Not evidence for a rule.

# GD across 2008-2026 (HINDSIGHT)

Computed on 2026-12-25 by `python3 retro/tools/all_years_summary.py GD` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that
label would have been right: a label adds information only above it. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 313 | 141 (45%) | 56% | +15.2% | -12.5 | 32% |
| FAIR | 11 | 1 (9%) | 34% | -4.1% | -47.9 | 27% |
| RICH | 562 | 207 (37%) | 44% | +29.8% | +2.8 | 52% |
| All | 886 | 349 (39%) |  | +27.3% | -3.0 | 45% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 51.50-93.41 | 52/0/0 | -13.8% | -7.2 | 5 | 18 of 52 |
| 2009 | 36.49-69.01 | 53/0/0 | +29.7% | -14.5 | 24 | 24 of 53 |
| 2010 | 57.37-78.60 | 52/0/0 | +4.3% | -20.4 | 0 | 0 of 52 |
| 2011 | 55.92-78.11 | 52/0/0 | +17.4% | -13.0 | 23 | 23 of 52 |
| 2012 | 62.13-73.38 | 52/0/0 | +88.5% | +40.5 | 52 | 52 of 52 |
| 2013 | 65.88-95.55 | 3/1/49 | +85.2% | +53.9 | 53 | 3 of 53 |
| 2014 | 95.10-145.36 | 0/0/51 | +27.8% | +13.8 | 7 | 0 of 51 |
| 2015 | 131.27-151.61 | 0/0/53 | +43.9% | +20.3 | 49 | 0 of 53 |
| 2016 | 125.99-178.67 | 0/0/52 | +40.5% | +5.9 | 36 | 16 of 52 |
| 2017 | 177.46-213.86 | 0/0/52 | -5.7% | -29.6 | 0 | 52 of 52 |
| 2018 | 150.49-229.95 | 2/5/45 | -17.8% | -40.8 | 0 | 45 of 52 |
| 2019 | 157.77-192.67 | 26/3/23 | +12.1% | -39.4 | 0 | 23 of 52 |
| 2020 | 113.99-188.06 | 21/2/30 | +62.4% | +28.7 | 45 | 30 of 53 |
| 2021 | 150.43-209.52 | 0/0/52 | +22.6% | +23.1 | 10 | 0 of 52 |
| 2022 | 206.54-255.74 | 0/0/52 | +29.6% | -4.0 | 19 | 17 of 52 |
| 2023 | 205.25-259.67 | 0/0/52 | +38.5% | -7.0 | 35 | 17 of 52 |
| 2024 | 249.34-309.47 | 0/0/51 | +30.4% | -7.1 | 20 | 29 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 360 | +32.7% | -5.0 | 42% |
| tier ACCUMULATE | 33 | +58.1% | +40.6 | 67% |
| tier WATCHLIST | 46 | +40.8% | -1.5 | 46% |
| tier AVOID | 447 | +25.7% | -2.9 | 45% |
| price below the EPP floor | 230 | +28.6% | -13.4 | 31% |
| price above the EPP floor | 656 | +27.2% | -0.2 | 50% |
| CHEAP on the highest EPS of the history | 266 | +15.4% | -10.0 | 35% |
| CHEAP on a lower EPS | 47 | +14.8% | -13.8 | 15% |
| label holds in every robustness variant | 731 | +25.7% | -5.3 | 41% |
| label changes in some variant | 155 | +56.7% | +20.4 | 61% |

- **The labels did worse than no label.** CHEAP was right on 45% of its dates against 56% for calling every date CHEAP, RICH on 37% against 44%, FAIR on 9% against 34%. RICH dates returned more than CHEAP ones (+29.8% against +15.2%).
- **Whole years went one way whatever the label said.** 2012 (52 of 52), 2017 (52 of 52) and 2018 (45 of 52) were right almost throughout; 2010 (0 of 52), 2013 (3 of 53), 2014, 2015 and 2021 (0 each) were wrong almost throughout.
- **Two long misses explain most of it.** CHEAP in 2008-2011: the multiple was low against 1998-2007 and stayed low (65 of 209 right). RICH in 2013-2016: it was high against 2008-2012 and went on rising (16 of 205 right). In both the ten-year median was the
  wrong anchor for years, because the level of the multiple had changed.
- **Within each year the price ranked the dates; across years it did so weakly.** P/E percentile (-0.24) and the gap to the floor (-0.25) have the right sign in all 17 years, Ratio B (-0.25) in 15. The dates of one year share their end prices, so a
  lower entry price raises the return by arithmetic: the figure across all dates is the harder test.
- **The dashboard ranked the wrong way (-0.39, wrong in 11 of 17 years).** Its signals follow the last quarter, which was often at its best before falls and at its worst near lows. The adjusted gap, which leans on it, is close to nothing (+0.10).
- **Below the EPP floor only 71 of 230 dates beat SPY,** 57 of them in 2012 (37 of 39) and 2020 (20 of 20). In 2008-2011 it was 14 of 171: the floor came from the multiples of a richer decade.
- **Doubtful labels came before better returns:** the 155 dates whose label changes in some robustness variant returned a median +56.7%, 20 points over SPY; the 731 firm ones +25.7%, 5 points behind.
- **The tiers do not rank:** BUY beat SPY on 42% of its dates, AVOID on 45%. ACCUMULATE (67%) has 33 dates, 16 of them in 2013.
- **The kind** is CYCLICAL to 2010-02-12 and DURABLE from the FY2009 10-K (2010-02-19). It changes the label only.
- **Not scored yet:** the last date, 2026-12-18, is RICH with an AVOID tier at $367.42.
- **Hypotheses, to test elsewhere and never to fold into GD's method:** (1) when the multiple has stayed outside the middle of its ten-year range for more than about two years, the range no longer describes the stock; (2) RICH on the adjusted gap alone, without
  Ratio B, is not a sell signal (104 of the 112 scored dates of that sort failed, 49 of them in 2013); (3) the panic floor is worth reading after a sudden fall in price, not after a slow loss of the multiple.
