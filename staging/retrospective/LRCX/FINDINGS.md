# LRCX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 LRCX weekly dates from 2008-01-04 to 2013-12-31 (Lam Research Corporation, Nasdaq: LRCX), first 2008-2009, then 2010-2013. They are **labels and hypotheses**: never feed them back into the method or
the fact sheet. The batch was scored only after its point-in-time build (825daa9b4b), controls and sensitivities (8d4b87a8a4) and README section with the firewall result (417954eaf0) were committed and pushed; the
outcomes were computed on 2026-12-24. Every date has its 6-month, 1-, 2- and 3-year horizons. Lam paid no dividend in any of them, so total returns are price returns. The 15%/yr hurdle is +32.2% over two years and
+52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even count take the upper middle value. The tables come from
`python3 retro/generators/lrcx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +8.4% | -17.4% to +161.0% | 14 | 47 | -4.1% | 47 |
| FY07E $2.34 (2008-01-04 to 2008-03-28) | 13 | -11.1% | -17.4% to +9.2% | 0 | 9 | -23.2% | 9 |
| FY08E $4.85 (2008-04-04 to 2008-07-25) | 17 | +0.6% | -14.3% to +35.1% | 1 | 16 | -11.0% | 16 |
| FY09E $3.47 (2008-07-31 to 2008-12-26) | 22 | +95.8% | -2.2% to +161.0% | 13 | 22 | +71.4% | 22 |
| latest print Q1 FY08 (2008-01-04 to 2008-01-18) | 3 | -0.3% | -11.5% to +9.2% | 0 | 2 | -28.2% | 2 |
| latest print Q2 FY08 (2008-01-25 to 2008-04-18) | 13 | -11.1% | -17.4% to -3.3% | 0 | 9 | -21.8% | 9 |
| latest print Q3 FY08 (2008-04-25 to 2008-07-25) | 14 | +6.3% | -8.9% to +35.1% | 1 | 14 | -6.2% | 14 |
| latest print Q4 FY08 (2008-07-31 to 2008-10-17) | 12 | +17.3% | -2.2% to +95.8% | 3 | 12 | +15.6% | 12 |
| latest print Q1 FY09 (2008-10-24 to 2008-12-26) | 10 | +135.0% | +104.8% to +161.0% | 10 | 10 | +94.0% | 10 |

- **CHEAP held on 47 of 52 dates, mostly by falling less far behind than the market.** Only 14 cleared the hurdle: 2008-07-25 and the 13 from 2008-10-03. SPY's own two-year return from these dates was -18.7% to +56.9%. The five
  misses are 2008-01-18, 02-29, 03-07, 03-14 and 04-04 ($38-44).
- **The class did not see the fall coming.** Every entry to 2008-09-19 sat through a drawdown of 55-66% (the low is $15.00 on 2008-11-19), while the model said CHEAP and BUY, robust 8 of 8, throughout.
- **The higher the anchor, the emptier the discount.** On FY07's $4.85 the price read as 6.5-9.0 times earnings and sat under the EPP floor on 16 of 17 dates; the median two-year return was +0.6%. FY2008 brought $3.47 and FY2009 a loss.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.90 and the average price of months 12-24 at -0.94; the EPP gap at -0.77 and -0.71. Ratio B (-0.12) and the adjusted gap (+0.23) say little,
  and the proxy composite has the wrong sign (-0.63), since it fell with the quarters while entries got cheaper.
- Over three years all 52 dates beat SPY and 12 cleared the hurdle (-6.4% to +147.6%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +68.1% | -5.6% to +202.1% | 32 | 40 | +65.7% | 42 |
| FY09E $3.47 (2009-01-02 to 2009-07-24) | 30 | +100.9% | +38.2% to +202.1% | 30 | 28 | +83.9% | 30 |
| FY10E $3.47 (2009-07-31 to 2009-12-31) | 23 | +16.7% | -5.6% to +36.0% | 2 | 12 | +36.1% | 12 |
| latest print Q1 FY09 (2009-01-02 to 2009-01-23) | 4 | +134.9% | +100.9% to +137.7% | 4 | 4 | +83.9% | 4 |
| latest print Q2 FY09 (2009-01-30 to 2009-04-17) | 12 | +141.5% | +86.6% to +202.1% | 12 | 12 | +91.6% | 12 |
| latest print Q3 FY09 (2009-04-24 to 2009-07-24) | 14 | +75.5% | +38.2% to +94.6% | 14 | 12 | +78.5% | 14 |
| latest print Q4 FY09 (2009-07-31 to 2009-10-16) | 12 | +19.1% | +7.0% to +36.0% | 2 | 8 | +48.1% | 8 |
| latest print Q1 FY10 (2009-10-23 to 2009-12-31) | 11 | +11.8% | -5.6% to +31.4% | 0 | 4 | +28.2% | 4 |

- **CHEAP held on 42 of 53 dates.** All 30 entries to 2009-07-24 cleared the hurdle (+38.2% to +202.1%). Of the 23 after, two cleared it (2009-07-31 and 08-14) and 12 beat SPY. The 11 misses are 2009-09-04 to 09-25, 2009-10-23 and 2009-11-27 to 12-31
  ($32-39).
- **The best returns came with the worst quarters.** The entries on the December 2008 quarter (revenue -53.6%, a loss) have a median of +141.5%; those on the September 2009 quarter, the first back in profit, +11.8%.
- **The price ranked them again:** Spearman -0.95 on the two-year return and -0.98 on the months 12-24 average; the EPP gap the same, on one constant anchor; Ratio B -0.89. The adjusted gap (+0.20) and the proxy composite (-0.35, wrong sign) do not.
- Over three years 22 of 53 cleared the hurdle but only 13 beat SPY (-11.2% to +114.3%).

## Across 2008-2009

- **One class for two years, two outcomes.** CHEAP and BUY on all 105 dates; the call held on 89, but the hurdle was cleared on 46. Two-year returns ran from -17.4% to +202.1%, and the entry price alone ranks them at -0.96.
- **BULL never came near.** The BULL price rests on growth from FY2004's trough. No two-year price reached more than 0.38 times it; prices landed nearest BEAR on 73 dates and BASE on 32. Ratio B near zero was a statement about that trough.
- **The variants that turned RICH were no better guide.** The 22 dates on which one robustness variant read RICH (2009-04-24 to 07-24 and 08-28 to 10-16) include 14 that all cleared the hurdle.
- **The first 13 dates, on FY06's old $2.34,** returned -17.4% to +9.2%; 9 beat SPY. The later, higher anchor of April to July 2008 did little better.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) for a cyclical supplier, a low multiple of peak earnings under the floor is weak evidence before the downturn's first loss quarters;
  (2) a history that starts in a trough year gives a BULL growth rate that turns Ratio B, and with it the tier, into a constant; (3) once anchor and window stand still, only price-driven measures rank the outcomes.

# 2010-2013

The 209 dates from 2010-01-08 to 2013-12-31 were scored on 2026-12-24, after their build (846c81192e), sensitivities (5747b80a78) and README section with the firewall result (56adb711d7) were committed and pushed. Every date has its 6-month, 1-, 2- and
3-year horizons. RICH "holds" when the stock misses the hurdle and does not beat SPY. The tables come from `python3 retro/generators/lrcx/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-11-26) | 47 | -7.0% | -25.4% to +32.7% | 1 | 3 | +4.7% | 3 |
| class FAIR, legacy tier BUY (2010-12-03 to 2010-12-31) | 5 | -30.1% | -31.1% to -29.2% | 0 | 0 | -27.2% | 0 |
| FY10E $3.47 (2010-01-08 to 2010-07-23) | 29 | +5.5% | -18.6% to +32.7% | 1 | 3 | +9.5% | 3 |
| FY11E $2.71 (2010-07-30 to 2010-12-31) | 23 | -21.0% | -31.1% to -5.3% | 0 | 0 | -7.3% | 0 |
| latest print Q1 FY10 (2010-01-08 to 2010-01-22) | 3 | +4.6% | -6.2% to +23.2% | 0 | 0 | +21.4% | 0 |
| latest print Q2 FY10 (2010-01-29 to 2010-04-16) | 12 | +20.8% | +5.5% to +32.7% | 1 | 3 | +25.3% | 3 |
| latest print Q3 FY10 (2010-04-23 to 2010-07-23) | 14 | -7.0% | -18.6% to +8.6% | 0 | 0 | +2.7% | 0 |
| latest print Q4 FY10 (2010-07-30 to 2010-10-15) | 12 | -13.0% | -25.2% to -5.3% | 0 | 0 | +0.4% | 0 |
| latest print Q1 FY11 (2010-10-22 to 2010-12-31) | 11 | -25.4% | -31.1% to -18.3% | 0 | 0 | -19.5% | 0 |

- **BUY on every date, and the call held on 3** (2010-01-29, 02-05 and 03-19). One date cleared the hurdle, 3 beat SPY, whose own two-year return was +15.7% to +38.6%. Over three years none did either.
- **The rebound quarters misled most.** With revenue up 219-263% on the year before, BASE grew at +221% to +266% a year; the 26 entries on those two prints returned -25.2% to +8.6%.
- The entry price ranked the outcomes at Spearman -0.91 and the EPP gap at -0.95; Ratio B (-0.11) and the adjusted gap (-0.09) said nothing.
- The 5 FAIR dates of December ($49-52) did worst, with a median of -30.1%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 36 | +22.0% | -27.5% to +47.3% | 10 | 0 | +4.8% | 10 |
| class FAIR, legacy tier BUY (2011-02-18 to 2011-04-01) | 5 | -26.2% | -27.5% to -24.2% | 0 | 0 | -33.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-04-21 to 2011-07-22) | 11 | +1.4% | -15.0% to +12.8% | 0 | 0 | -17.2% | 0 |
| FY11E $2.71 (2011-01-07 to 2011-07-22) | 29 | -15.9% | -27.5% to +18.0% | 0 | 0 | -23.6% | 0 |
| FY12E $5.79 (2011-07-29 to 2011-12-30) | 23 | +28.4% | +17.5% to +47.3% | 10 | 0 | +8.4% | 10 |
| latest print Q1 FY11 (2011-01-07 to 2011-01-21) | 3 | -20.4% | -27.5% to -19.7% | 0 | 0 | -24.7% | 0 |
| latest print Q2 FY11 (2011-01-28 to 2011-04-15) | 12 | -21.3% | -27.5% to -15.9% | 0 | 0 | -28.6% | 0 |
| latest print Q3 FY11 (2011-04-21 to 2011-07-22) | 14 | +1.6% | -15.0% to +18.0% | 0 | 0 | -13.9% | 0 |
| latest print Q4 FY11 (2011-07-29 to 2011-10-14) | 12 | +28.9% | +19.3% to +34.8% | 5 | 0 | +10.2% | 5 |
| latest print Q1 FY12 (2011-10-21 to 2011-12-30) | 11 | +27.3% | +17.5% to +47.3% | 5 | 0 | +8.2% | 5 |

- **The year splits at the anchor.** The 29 entries on FY10's $2.71 returned -27.5% to +18.0% and none cleared the hurdle. The 23 on FY11's $5.79, from 2011-07-29, returned +17.5% to +47.3% and 10 cleared it. No date beat SPY over two years; 25 did over three.
- The price ranked the outcomes again (-0.96), the EPP gap with it (-0.97).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-07-20) | 29 | +34.0% | +9.9% to +109.5% | 15 | 11 | +23.5% | 15 |
| class RICH, legacy tier AVOID (2012-07-27 to 2012-10-12) | 12 | +107.8% | +92.8% to +137.8% | 12 | 12 | +68.0% | 0 |
| class RICH, legacy tier WATCHLIST (2012-10-19 to 2012-12-28) | 11 | +123.6% | +96.6% to +138.7% | 11 | 11 | +77.4% | 0 |
| FY12E $5.79 (2012-01-06 to 2012-07-20) | 29 | +34.0% | +9.9% to +109.5% | 15 | 11 | +23.5% | 15 |
| FY13E $1.35 (2012-07-27 to 2012-12-28) | 23 | +116.9% | +92.8% to +138.7% | 23 | 23 | +71.5% | 0 |
| latest print Q1 FY12 (2012-01-06 to 2012-01-20) | 3 | +40.7% | +28.4% to +41.8% | 2 | 0 | +23.5% | 2 |
| latest print Q2 FY12 (2012-01-27 to 2012-04-13) | 12 | +25.0% | +9.9% to +31.8% | 0 | 0 | +15.7% | 0 |
| latest print Q3 FY12 (2012-04-20 to 2012-07-20) | 14 | +72.8% | +30.6% to +109.5% | 13 | 11 | +39.5% | 13 |
| latest print Q4 FY12 (2012-07-27 to 2012-10-12) | 12 | +107.8% | +92.8% to +137.8% | 12 | 12 | +68.0% | 0 |
| latest print Q1 FY13 (2012-10-19 to 2012-12-28) | 11 | +123.6% | +96.6% to +138.7% | 11 | 11 | +77.4% | 0 |

- **The class was the wrong way round.** The 29 CHEAP dates have a median of +34.0% and held on 15; the 23 RICH dates, from 2012-07-27, have a median of +116.9%, all cleared the hurdle and all beat SPY, so RICH held on none.
- The change of class came from the anchor, not the price: $5.79 to $1.35 with the stock at $32-36, near the low of the year. From then on the EPP gap ranks the wrong way (+0.53 over the year).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-03-08) | 7 | +94.7% | +84.7% to +110.1% | 7 | 7 | +64.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-01-25 to 2013-04-19) | 9 | +84.5% | +71.5% to +100.8% | 9 | 9 | +73.2% | 0 |
| class RICH, legacy tier AVOID (2013-04-26 to 2013-12-31) | 37 | +54.4% | +25.9% to +89.2% | 33 | 37 | +54.8% | 0 |
| FY13E $1.35 (2013-01-04 to 2013-07-26) | 30 | +83.2% | +54.6% to +110.1% | 30 | 30 | +63.7% | 0 |
| FY14E $0.66 (2013-08-02 to 2013-12-31) | 23 | +47.1% | +25.9% to +58.4% | 19 | 23 | +48.7% | 0 |
| latest print Q1 FY13 (2013-01-04 to 2013-01-18) | 3 | +108.8% | +94.7% to +110.1% | 3 | 3 | +72.3% | 0 |
| latest print Q2 FY13 (2013-01-25 to 2013-04-19) | 13 | +88.2% | +71.5% to +100.8% | 13 | 13 | +64.7% | 0 |
| latest print Q3 FY13 (2013-04-26 to 2013-07-26) | 14 | +73.9% | +54.6% to +89.2% | 14 | 14 | +60.3% | 0 |
| latest print Q4 FY13 (2013-08-02 to 2013-10-18) | 12 | +46.7% | +25.9% to +58.4% | 8 | 12 | +57.0% | 0 |
| latest print Q1 FY14 (2013-10-25 to 2013-12-31) | 11 | +50.2% | +38.6% to +57.6% | 11 | 11 | +45.2% | 0 |

- **RICH on all 53 dates, right on none.** All beat SPY; 49 cleared the hurdle (the misses are 2013-09-27 to 10-18, at $51-54). The lowest two-year return was +25.9%.
- Every price two years later landed nearest the model's BULL case. The multiple of 71-83 times a merger year's GAAP earnings was no sign of an expensive stock.
- Within the year the entry price still ranked the outcomes (-0.88).

## Across 2010-2013

- **The call held on 28 of 209 dates** (89 of 105 in 2008-2009). CHEAP held on 28 of 123, FAIR on none of 10, RICH on none of 76. Medians run against the labels: CHEAP +17.5%, FAIR -27.5%, RICH +83.2%.
- **One mechanism explains both halves.** The last full year stands as current-year EPS, so the model calls the stock cheap while a peak year is the anchor (2010-2011, and to July 2012) and rich once the trough year replaces it. For this cyclical supplier the
  class lagged the cycle.
- **GAAP after the merger added to it.** The amortization of acquired intangible assets and the merger's costs cut FY2012 and FY2013. But leaving out the listed one-offs moves only 9 classes to FAIR, so the trough and the anchor rule matter more than the charges.
- **Within a year, the entry price ranks the two-year returns** (-0.86 to -0.96 in each of the four years, as in 2008 and 2009). Across the four years it does so weakly (-0.40), and the adjusted gap has the wrong sign (-0.74).
- **Across 2008-2013** the call held on 117 of 314 dates; 144 cleared the hurdle and 177 beat SPY.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) for a cyclical supplier a last-full-year anchor makes the class a lagging indicator, wrong at both turns; (2) revenue growth measured on a trough
  quarter is no guide to the next two years; (3) a very high multiple of a trough or merger year's GAAP earnings is not evidence of a rich price.
