# LRCX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 LRCX weekly dates from 2008-01-04 to 2026-12-18 (Lam Research Corporation, Nasdaq: LRCX), first 2008-2009, then 2010-2013, 2014-2017, 2018-2021 and 2022-2026, with a section across all years at the end. They are **labels and hypotheses**: never feed them back into the method or
the fact sheet. The 2008-2009 batch was scored only after its point-in-time build (825daa9b4b), controls and sensitivities (8d4b87a8a4) and README section with the firewall result (417954eaf0) were committed and pushed; the
outcomes were computed on 2026-12-24. Every date to 2021 has its 6-month, 1-, 2- and 3-year horizons. Lam paid no dividend before July 2014 (first ex-dividend date 2014-06-09), so the total returns of dates whose horizon ends before that are price returns. The 15%/yr hurdle is +32.2% over two years and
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

# 2014-2017

Scored only after the point-in-time build (d2965ed40f, 79ab2a9c69), sensitivities (c0655d7d59) and README section with the firewall result (f7052ab1db) were committed and pushed; the outcomes were computed on 2026-12-24.
Every date has all four horizons. The tables come from `python3 retro/generators/lrcx/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +33.9% | +22.5% to +58.4% | 32 | 51 | +13.6% | 0 |
| FY14E $0.66 (2014-01-10 to 2014-07-25) | 29 | +36.1% | +22.5% to +58.4% | 17 | 29 | +34.0% | 0 |
| FY15E $3.62 (2014-08-01 to 2014-12-26) | 22 | +33.2% | +24.0% to +58.3% | 15 | 22 | +8.1% | 0 |
| latest print Q1 FY14 (2014-01-10 to 2014-01-24) | 3 | +31.4% | +28.3% to +37.2% | 1 | 3 | +40.6% | 0 |
| latest print Q2 FY14 (2014-01-31 to 2014-04-17) | 12 | +45.8% | +28.9% to +58.4% | 11 | 12 | +42.9% | 0 |
| latest print Q3 FY14 (2014-04-25 to 2014-07-25) | 14 | +30.1% | +22.5% to +45.7% | 5 | 14 | +15.9% | 0 |
| latest print Q4 FY14 (2014-08-01 to 2014-10-17) | 12 | +33.2% | +24.2% to +58.3% | 10 | 12 | +9.6% | 0 |
| latest print Q1 FY15 (2014-10-24 to 2014-12-26) | 10 | +33.9% | +24.0% to +37.8% | 5 | 10 | +6.3% | 0 |

- **RICH and AVOID on all 51 dates, right on none.** All beat SPY; 32 cleared the hurdle, and over three years all 51 did (+103% to +187%).
- **The change of anchor did not show in the returns.** The 29 dates on FY2013's $0.66 (P/E 77-109x) have a median of +36.1%, the 22 on FY2014's $3.62 (18-23x) +33.2%.
- Entry price ranked the outcomes at Spearman -0.49, more weakly than in the years before.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 41 | +91.9% | +36.1% to +186.9% | 41 | 41 | +34.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2015-07-31 to 2015-07-31) | 1 | +113.9% | +113.9% to +113.9% | 1 | 1 | +55.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2015-08-07 to 2015-10-16) | 10 | +142.9% | +119.1% to +187.7% | 10 | 10 | +80.6% | 10 |
| class CHEAP, legacy tier BUY (2015-09-25 to 2015-09-25) | 1 | +174.5% | +174.5% to +174.5% | 1 | 1 | +106.9% | 1 |
| FY15E $3.62 (2015-01-02 to 2015-07-24) | 30 | +82.1% | +36.1% to +121.3% | 30 | 30 | +31.0% | 0 |
| FY16E $3.7 (2015-07-31 to 2015-12-31) | 23 | +149.6% | +113.9% to +187.7% | 23 | 23 | +89.4% | 11 |
| latest print Q1 FY15 (2015-01-02 to 2015-01-23) | 4 | +43.2% | +36.1% to +45.6% | 4 | 4 | +10.2% | 0 |
| latest print Q2 FY15 (2015-01-30 to 2015-04-17) | 12 | +58.9% | +39.9% to +85.2% | 12 | 12 | +20.6% | 0 |
| latest print Q3 FY15 (2015-04-22 to 2015-07-24) | 14 | +95.6% | +73.4% to +121.3% | 14 | 14 | +34.3% | 0 |
| latest print Q4 FY15 (2015-07-31 to 2015-10-16) | 12 | +142.9% | +113.9% to +187.7% | 12 | 12 | +80.6% | 11 |
| latest print Q1 FY16 (2015-10-22 to 2015-12-31) | 11 | +172.7% | +135.8% to +186.9% | 11 | 11 | +91.0% | 0 |

- **Every date cleared the hurdle and beat SPY,** the 42 RICH ones too (+36.1% to +186.9%).
- **The 11 CHEAP dates did best** (2015-08-07 to 10-16, median +142.9% against +91.9% for RICH). The adjusted gap ranked the year well (+0.89), the price less well (-0.58).
- The class turned back to RICH on 2015-10-22 with a price $4 higher, on a guide of +8% to +20% after one of +32% to +45%. The 11 dates from then on returned +135.8% to +186.9%, more than the CHEAP ones at the median (+172.7%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-10-14) | 40 | +142.2% | +51.3% to +209.1% | 40 | 40 | +122.1% | 0 |
| class FAIR, legacy tier AVOID (2016-01-15 to 2016-01-15) | 1 | +182.1% | +182.1% to +182.1% | 1 | 1 | +133.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-10-21 to 2016-12-30) | 5 | +53.9% | +33.4% to +61.2% | 5 | 5 | +78.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-10-28 to 2016-11-04) | 2 | +64.7% | +49.8% to +64.7% | 2 | 2 | +94.0% | 0 |
| class RICH, legacy tier WATCHLIST (2016-11-18 to 2016-12-23) | 4 | +38.5% | +22.9% to +46.1% | 3 | 4 | +70.6% | 0 |
| FY16E $3.7 (2016-01-08 to 2016-07-22) | 29 | +153.7% | +98.7% to +209.1% | 29 | 29 | +125.4% | 0 |
| FY17E $5.22 (2016-07-29 to 2016-12-30) | 23 | +61.2% | +22.9% to +116.4% | 22 | 23 | +92.8% | 0 |
| latest print Q1 FY16 (2016-01-08 to 2016-01-22) | 3 | +185.3% | +182.1% to +209.1% | 3 | 3 | +133.7% | 0 |
| latest print Q2 FY16 (2016-01-29 to 2016-04-15) | 12 | +166.7% | +139.2% to +199.8% | 12 | 12 | +126.1% | 0 |
| latest print Q3 FY16 (2016-04-22 to 2016-07-22) | 14 | +142.2% | +98.7% to +175.7% | 14 | 14 | +125.4% | 0 |
| latest print Q4 FY16 (2016-07-29 to 2016-10-14) | 12 | +86.8% | +51.3% to +116.4% | 12 | 12 | +104.2% | 0 |
| latest print Q1 FY17 (2016-10-21 to 2016-12-30) | 11 | +46.1% | +22.9% to +64.7% | 10 | 11 | +73.7% | 0 |

- **No call held.** RICH on 44 dates with a median of +133.4%, FAIR on 8 with +56.8%. All beat SPY and 51 cleared the hurdle.
- The guides of January to July 2016 (-12% to +8%) kept BASE between -9.0% and +0.7%; the 38 entries on them, 2016-01-29 to 10-14, returned +51.3% to +199.8%. The flat guides came just before the strongest revenue growth of the range (+52% to +64% from March 2017).
- The price ranked the outcomes almost perfectly (-0.96): the stock rose through the year and the two-year windows end in 2018, some of them at that year's low.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2017-01-06 to 2017-10-19) | 4 | +35.5% | +20.1% to +36.4% | 3 | 3 | +57.7% | 2 |
| class FAIR, legacy tier BUY (2017-01-27 to 2017-04-13) | 10 | +53.8% | +44.3% to +62.5% | 10 | 10 | +44.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2017-03-31 to 2017-04-07) | 2 | +55.8% | +44.4% to +55.8% | 2 | 2 | +31.3% | 0 |
| class RICH, legacy tier WATCHLIST (2017-04-20 to 2017-11-24) | 18 | +31.5% | +14.0% to +46.8% | 8 | 14 | +8.3% | 3 |
| class RICH, legacy tier ACCUMULATE (2017-06-30 to 2017-06-30) | 1 | +37.7% | +37.7% to +37.7% | 1 | 1 | +18.6% | 0 |
| class CHEAP, legacy tier BUY (2017-07-28 to 2017-10-06) | 11 | +32.1% | +27.9% to +41.7% | 5 | 11 | +4.1% | 11 |
| class CHEAP, legacy tier ACCUMULATE (2017-10-13 to 2017-12-29) | 5 | +55.8% | +28.9% to +64.1% | 4 | 5 | +8.3% | 5 |
| class CHEAP, legacy tier WATCHLIST (2017-12-01 to 2017-12-01) | 1 | +46.1% | +46.1% to +46.1% | 1 | 1 | +4.9% | 1 |
| FY17E $5.22 (2017-01-06 to 2017-07-21) | 29 | +42.4% | +14.0% to +62.5% | 20 | 25 | +30.2% | 4 |
| FY18E $9.24 (2017-07-28 to 2017-12-29) | 23 | +35.2% | +20.1% to +64.1% | 14 | 22 | +2.8% | 18 |
| latest print Q1 FY17 (2017-01-06 to 2017-01-20) | 3 | +35.5% | +33.6% to +36.4% | 3 | 3 | +57.7% | 1 |
| latest print Q2 FY17 (2017-01-27 to 2017-04-13) | 12 | +53.8% | +44.3% to +62.5% | 12 | 12 | +44.5% | 0 |
| latest print Q3 FY17 (2017-04-20 to 2017-07-21) | 14 | +28.7% | +14.0% to +46.8% | 5 | 10 | +12.1% | 3 |
| latest print Q4 FY17 (2017-07-28 to 2017-10-13) | 12 | +32.1% | +27.9% to +41.7% | 5 | 12 | +4.1% | 12 |
| latest print Q1 FY18 (2017-10-19 to 2017-12-29) | 11 | +38.4% | +20.1% to +64.1% | 9 | 10 | -8.4% | 6 |

- **CHEAP held on all 17 dates** (median +36.8%), though 7 of them only against SPY: 10 cleared the hurdle. RICH held on 3 of 19 (2017-06-02, 06-09 and 07-14), the only RICH dates since 2008 to do so, and FAIR on 2 of 16.
- **RICH was the weakest class at the median** (+31.5% against +36.8% for CHEAP and +48.3% for FAIR), as its label says, but 15 of its 19 dates beat SPY.
- Every window holds the fall of 2018: a drawdown of 46.1% to 2018-12-24. The average price of months 12 to 24 was below the entry on 10 of the 15 dates from 2017-09-22 on.

## Across 2014-2017

- **The call held on 33 of 208 dates:** CHEAP on 28 of 28, FAIR on 2 of 24, RICH on 3 of 156. 170 dates cleared the hurdle and 203 beat SPY, so RICH was wrong because almost every entry did well, not because it picked the best ones.
- **The classes hardly differ in what followed:** medians of +55.8% (CHEAP), +51.7% (FAIR) and +51.2% (RICH). By tier ACCUMULATE has the highest median (+113.9%, from 11 dates of 2015) and AVOID (+70.5%) beats BUY (+44.3%).
- **Growth in earnings outran a median multiple of trough years.** The window's median of 14-15x and its FY2012-FY2013 anchor years made 17-31x look expensive while EPS went from $0.66 to $9.24. As in 2012-2013, the last-full-year anchor lagged, this time on the way up.
- **BASE's one-quarter guide moved the class both ways without skill:** the low guides of 2016 preceded the best growth, the high ones of 2017 a fall of 46%.
- No measure ranks the two-year returns over the four years (price -0.23, EPP gap -0.33, adjusted gap +0.09, Ratio B -0.09). Within a year the price does, from -0.33 to -0.96.
- **Across 2008-2017** the call held on 150 of 522 dates (CHEAP 145 of 256, FAIR 2 of 34, RICH 3 of 232); 314 cleared the hurdle and 380 beat SPY.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) RICH against a company's own ten-year range says little while earnings leave a trough; (2) CHEAP from this method was reliable when the anchor
  year was itself a growing one (2015 and 2017), unlike in 2010-2011; (3) a next-quarter guide against the year-ago quarter is a poor stand-in for two years of growth in either direction.

# 2018-2021

209 more dates, 2018-01-05 to 2021-12-31. Scored only after this range's point-in-time build (9d48c1c46d), controls and sensitivities (12a25d6592) and README section with the firewall result (a2fa39d718) were committed and pushed;
the outcomes were computed on 2026-12-24. Every date has its 6-month, 1-, 2- and 3-year horizons. The tables come from `python3 retro/generators/lrcx/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2018-01-05 to 2018-06-08) | 6 | +62.4% | +46.0% to +85.0% | 6 | 6 | +23.7% | 6 |
| class RICH, legacy tier WATCHLIST (2018-01-19 to 2018-04-13) | 2 | +52.4% | +31.4% to +52.4% | 1 | 2 | +17.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-01-26 to 2018-06-01) | 12 | +36.3% | -1.0% to +68.4% | 9 | 12 | +22.5% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-09 to 2018-08-03) | 9 | +95.2% | +67.6% to +108.5% | 9 | 9 | +46.5% | 9 |
| class RICH, legacy tier AVOID (2018-03-09 to 2018-03-16) | 2 | +22.4% | -0.3% to +22.4% | 0 | 2 | +6.5% | 0 |
| class CHEAP, legacy tier BUY (2018-08-10 to 2018-12-28) | 21 | +156.5% | +104.2% to +287.4% | 21 | 21 | +100.3% | 21 |
| FY18E $9.24 (2018-01-05 to 2018-07-20) | 29 | +54.3% | -1.0% to +104.0% | 23 | 29 | +22.9% | 15 |
| FY19E $13.2 (2018-07-27 to 2018-12-28) | 23 | +137.7% | +93.2% to +287.4% | 23 | 23 | +99.9% | 23 |
| latest print Q1 FY18 (2018-01-05 to 2018-01-19) | 3 | +54.3% | +52.4% to +60.5% | 3 | 3 | +7.0% | 2 |
| latest print Q2 FY18 (2018-01-26 to 2018-04-13) | 12 | +55.4% | -1.0% to +95.2% | 7 | 12 | +19.0% | 4 |
| latest print Q3 FY18 (2018-04-19 to 2018-07-20) | 14 | +62.4% | +24.6% to +104.0% | 13 | 14 | +33.6% | 9 |
| latest print Q4 FY18 (2018-07-27 to 2018-10-12) | 12 | +114.4% | +93.2% to +164.1% | 12 | 12 | +80.3% | 12 |
| latest print Q1 FY19 (2018-10-18 to 2018-12-28) | 11 | +203.0% | +137.7% to +287.4% | 11 | 11 | +116.4% | 11 |

- **CHEAP held on all 36 dates and each cleared the hurdle,** with a median of +108.8% against +36.3% for FAIR (12 dates, two of them held) and +31.4% for RICH (4, none held). Every date beat SPY, and over three years all 52 cleared the hurdle.
- **The fall of late 2018 was the best entry.** The 26 dates from 2018-07-27 to 2019-01-18, on $13.17 and at 10-14x, are all CHEAP and returned +93.2% to +287.4%, on guides between -13% and +3%.
- The entry price ranked the year at -0.94: the four weakest returns come from entries of March 2018, before a drawdown of 46%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-06-14) | 13 | +244.1% | +195.7% to +277.7% | 13 | 13 | +118.8% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2019-02-15 to 2019-07-05) | 5 | +243.3% | +199.4% to +254.2% | 5 | 5 | +146.6% | 5 |
| class FAIR, legacy tier ACCUMULATE (2019-04-05 to 2019-08-30) | 17 | +216.3% | +191.9% to +253.1% | 17 | 17 | +147.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-09-06 to 2019-10-18) | 6 | +162.6% | +140.2% to +172.9% | 6 | 6 | +137.0% | 0 |
| class RICH, legacy tier WATCHLIST (2019-10-11 to 2019-11-22) | 2 | +150.7% | +137.3% to +150.7% | 2 | 2 | +134.9% | 0 |
| class RICH, legacy tier AVOID (2019-10-25 to 2019-12-27) | 9 | +127.1% | +108.2% to +158.9% | 9 | 9 | +109.0% | 0 |
| FY19E $13.2 (2019-01-04 to 2019-07-26) | 30 | +235.4% | +195.7% to +277.7% | 30 | 30 | +121.0% | 18 |
| FY20E $13.7 (2019-08-02 to 2019-12-27) | 22 | +151.1% | +108.2% to +232.9% | 22 | 22 | +130.6% | 0 |
| latest print Q1 FY19 (2019-01-04 to 2019-01-18) | 3 | +264.9% | +253.0% to +277.5% | 3 | 3 | +133.9% | 3 |
| latest print Q2 FY19 (2019-01-25 to 2019-04-18) | 13 | +223.9% | +195.7% to +248.8% | 13 | 13 | +108.4% | 10 |
| latest print Q3 FY19 (2019-04-26 to 2019-07-26) | 14 | +243.3% | +201.2% to +277.7% | 14 | 14 | +150.6% | 5 |
| latest print Q4 FY19 (2019-08-02 to 2019-10-18) | 12 | +172.9% | +137.3% to +232.9% | 12 | 12 | +139.9% | 0 |
| latest print Q1 FY20 (2019-10-25 to 2019-12-27) | 10 | +146.1% | +108.2% to +158.9% | 10 | 10 | +110.1% | 0 |

- **Every date cleared the hurdle and beat SPY,** whatever its class: medians of +244.1% (CHEAP, 18), +203.0% (FAIR, 23) and +137.3% (RICH, 11). No FAIR or RICH call held.
- The order of the classes was right, their levels were not: RICH from 2019-10-25 returned +108.2% to +158.9%.
- BASE was between -28.8% and -3.3% a year, on guides below the year before; the revenue of FY2020 and FY2021 then rose 4% and 46%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 31 | +37.4% | -11.7% to +149.7% | 17 | 19 | +81.2% | 12 |
| class FAIR, legacy tier WATCHLIST (2020-03-13 to 2020-05-15) | 3 | +99.6% | +88.7% to +102.8% | 3 | 3 | +136.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-09-11) | 2 | +196.3% | +57.1% to +196.3% | 2 | 2 | +226.3% | 2 |
| class RICH, legacy tier WATCHLIST (2020-03-27 to 2020-10-16) | 12 | +42.6% | -10.5% to +134.5% | 10 | 10 | +56.9% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-04-03 to 2020-09-18) | 2 | +145.8% | +37.4% to +145.8% | 2 | 2 | +180.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-09-04 to 2020-10-02) | 3 | +19.1% | +14.9% to +32.5% | 1 | 3 | +62.5% | 0 |
| FY20E $13.7 (2020-01-03 to 2020-07-24) | 30 | +85.7% | +25.4% to +196.3% | 27 | 28 | +106.4% | 3 |
| FY21E $15.1 (2020-07-31 to 2020-12-31) | 23 | +14.9% | -11.7% to +57.1% | 8 | 11 | +47.0% | 13 |
| latest print Q1 FY20 (2020-01-03 to 2020-01-24) | 4 | +140.4% | +106.3% to +149.7% | 4 | 4 | +104.9% | 0 |
| latest print Q2 FY20 (2020-01-31 to 2020-04-17) | 12 | +91.7% | +67.4% to +196.3% | 12 | 12 | +117.1% | 1 |
| latest print Q3 FY20 (2020-04-24 to 2020-07-24) | 14 | +72.1% | +25.4% to +102.8% | 11 | 12 | +105.4% | 2 |
| latest print Q4 FY20 (2020-07-31 to 2020-10-16) | 12 | +35.7% | -10.5% to +57.1% | 8 | 10 | +56.9% | 3 |
| latest print Q1 FY21 (2020-10-23 to 2020-12-31) | 11 | +1.8% | -11.7% to +22.0% | 0 | 1 | +10.3% | 10 |

- **RICH held on 14 of 46 dates,** two in July and twelve from 2020-10-09 on; 28 RICH dates cleared the hurdle.
- **The change came inside the year:** the 30 dates on $13.70 (to July) have a median of +85.7%, the 23 on $15.10 +14.9%. The price ranked the year at -0.86.
- The five dates between the withdrawn guide and the April release are CHEAP, FAIR and three times RICH, and returned +67.4% to +196.3%: only the CHEAP of 2020-03-20 held.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-07-23) | 29 | -8.0% | -23.5% to +10.7% | 0 | 1 | -22.9% | 28 |
| class RICH, legacy tier WATCHLIST (2021-07-30 to 2021-12-31) | 10 | +11.9% | +1.5% to +17.7% | 0 | 10 | -13.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-08-13 to 2021-10-29) | 7 | +14.6% | +6.0% to +17.6% | 0 | 7 | -3.7% | 7 |
| class RICH, legacy tier ACCUMULATE (2021-08-27 to 2021-11-05) | 5 | +6.0% | +3.5% to +17.1% | 0 | 5 | -14.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-09-10 to 2021-09-10) | 1 | +14.0% | +14.0% to +14.0% | 0 | 1 | -13.3% | 1 |
| FY21E $15.1 (2021-01-08 to 2021-07-23) | 29 | -8.0% | -23.5% to +10.7% | 0 | 1 | -22.9% | 28 |
| FY22E $26.9 (2021-07-30 to 2021-12-31) | 23 | +11.9% | +1.5% to +17.7% | 0 | 23 | -13.1% | 8 |
| latest print Q1 FY21 (2021-01-08 to 2021-01-22) | 3 | -11.3% | -14.1% to -8.8% | 0 | 0 | -14.1% | 3 |
| latest print Q2 FY21 (2021-01-29 to 2021-04-16) | 12 | -11.8% | -23.5% to +6.2% | 0 | 0 | -18.9% | 12 |
| latest print Q3 FY21 (2021-04-23 to 2021-07-23) | 14 | -1.4% | -15.6% to +10.7% | 0 | 1 | -24.6% | 13 |
| latest print Q4 FY21 (2021-07-30 to 2021-10-15) | 12 | +14.6% | +3.5% to +17.6% | 0 | 12 | -13.5% | 6 |
| latest print Q1 FY22 (2021-10-22 to 2021-12-31) | 11 | +10.8% | +1.5% to +17.7% | 0 | 11 | -12.2% | 2 |

- **No date cleared the hurdle.** The 29 dates to July 2021, RICH and AVOID on $15.10 at 32-44x, were right on 28: only one beat SPY.
- **The release of July 2021 turned the anchor to $26.90,** and from then on the same prices are CHEAP on 7 dates and RICH on 15. All 23 dates beat SPY by a little (+1.5% to +17.7%), so CHEAP held and RICH did not: the call check sees SPY's weak two years, not a good entry.
- Every window holds the fall of 2022, a drawdown of 56.8%, and the average price of months 12 to 24 was below the entry on all 52 dates.

## Across 2018-2021

- **The call held on 108 of 209 dates:** CHEAP on 63 of 63, FAIR on 3 of 41, RICH on 42 of 105. 133 dates cleared the hurdle and 167 beat SPY.
- **RICH was right on more than a few dates for the first time** (42, against 3 in the ten years before). Its median is +13.9%, against +137.6% for CHEAP and +154.9% for FAIR. The 40 RICH dates from 2020-10-23 to 2021-07-23, at the 78th to 90th percentile of the range, returned a median of -5.2%, and none cleared the hurdle.
  RICH before that (2019-10-11 to 2020-10-16) was wrong on 42 of 46 dates.
- **By tier** BUY (34 dates, all of 2018-2019) has a median of +203.3%, ACCUMULATE +104.0%, WATCHLIST +46.0% and AVOID +6.2%: the order the names promise.
- **The price against the anchor ranked the returns, the adjusted gap did not:** EPP gap -0.86, price -0.81, Ratio B -0.68, adjusted gap +0.01. The guide ranked them the wrong way round (-0.86): the lowest guides, of late 2018 and 2019, came before the best
  returns, the highest, of 2021, before the worst.
- Much of this is one cycle: a trough entry in 2018-2019 and a peak entry in 2021. 209 weekly dates with two-year windows are only a few independent observations.
- **Across 2008-2021** the call held on 258 of 731 dates (CHEAP 208 of 319, FAIR 5 of 75, RICH 45 of 337); 447 cleared the hurdle and 547 beat SPY.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) CHEAP with a falling guide, on an anchor year that earnings do not undercut for long, was the best entry; (2) RICH needs a high percentile, not just a
  price above the median multiple, to mean anything; (3) in a cyclical the next-quarter guide works as a contrary sign.

# 2022-2026

259 more dates, 2022-01-07 to 2026-12-18. Scored only after this range's point-in-time build, controls and sensitivities (c4e14ab84d) and README section with the firewall result (f75b3134ba) were committed and pushed;
the outcomes were computed on 2026-12-24 on completed closes to 2026-12-23. The two-year horizon exists to 2024-12-20 (155 dates), the three-year one to 2023-12-22 (103), the one-year one to 2025-12-19 (207) and the six-month one to 2026-06-18 (233).
Prices, dividends and returns are on each date's own share basis; the 10-for-1 split trades from 2024-10-03. The tables come from `python3 retro/generators/lrcx/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-01-14) | 2 | +11.5% | +6.0% to +11.5% | 0 | 2 | -9.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-01-21 to 2022-06-03) | 8 | +64.9% | +38.7% to +85.5% | 8 | 8 | +13.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-03-04 to 2022-04-01) | 4 | +88.6% | +72.5% to +89.6% | 4 | 4 | +25.6% | 0 |
| class CHEAP, legacy tier BUY (2022-03-11 to 2022-12-30) | 30 | +88.6% | +51.0% to +177.0% | 30 | 30 | +92.8% | 30 |
| class FAIR, legacy tier BUY (2022-04-22 to 2022-07-22) | 7 | +102.5% | +90.5% to +130.9% | 7 | 7 | +58.5% | 0 |
| class RICH, legacy tier BUY (2022-05-13 to 2022-05-13) | 1 | +86.7% | +86.7% to +86.7% | 1 | 1 | +51.3% | 0 |
| FY22E $26.9 (2022-01-07 to 2022-07-22) | 29 | +89.6% | +6.0% to +172.4% | 27 | 29 | +43.2% | 7 |
| FY23E $32.8 (2022-07-29 to 2022-12-30) | 23 | +81.3% | +51.0% to +177.0% | 23 | 23 | +94.7% | 23 |
| latest print Q1 FY22 (2022-01-07 to 2022-01-21) | 3 | +11.5% | +6.0% to +38.7% | 1 | 3 | -9.8% | 0 |
| latest print Q2 FY22 (2022-01-28 to 2022-04-14) | 12 | +77.7% | +47.2% to +113.0% | 12 | 12 | +24.6% | 3 |
| latest print Q3 FY22 (2022-04-22 to 2022-07-22) | 14 | +113.8% | +84.8% to +172.4% | 14 | 14 | +62.5% | 4 |
| latest print Q4 FY22 (2022-07-29 to 2022-10-14) | 12 | +88.6% | +51.0% to +177.0% | 12 | 12 | +94.7% | 12 |
| latest print Q1 FY23 (2022-10-21 to 2022-12-30) | 11 | +75.5% | +55.2% to +101.4% | 11 | 11 | +95.6% | 11 |

- **Every date beat SPY and all but two cleared the hurdle.** The two that did not are the first of the year, at $669-730 and 25-27x. CHEAP held on all 30 dates; FAIR and RICH on none.
- **The low was the best entry again:** the 12 dates of the Q4 FY22 print, down to $315 and 9.6x on 2022-10-14, are all CHEAP and returned +51.0% to +177.0%. The entry price ranked the year at -0.67.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-04-06) | 9 | +60.6% | +23.0% to +78.7% | 8 | 8 | +79.4% | 8 |
| class FAIR, legacy tier BUY (2023-02-03 to 2023-05-12) | 10 | +54.5% | +23.8% to +69.0% | 9 | 9 | +63.5% | 9 |
| class RICH, legacy tier BUY (2023-05-19 to 2023-11-03) | 18 | +65.9% | +31.7% to +171.7% | 17 | 15 | +33.3% | 1 |
| class RICH, legacy tier WATCHLIST (2023-07-28 to 2023-12-29) | 6 | +116.8% | +39.1% to +127.1% | 6 | 5 | +33.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-08-04 to 2023-12-08) | 9 | +59.1% | +45.0% to +145.3% | 9 | 8 | +23.8% | 0 |
| FY23E $32.8 (2023-01-06 to 2023-07-21) | 29 | +57.3% | +23.0% to +78.7% | 26 | 24 | +60.0% | 18 |
| FY24E $33.2 (2023-07-28 to 2023-12-29) | 23 | +114.8% | +39.1% to +171.7% | 23 | 21 | +34.5% | 0 |
| latest print Q1 FY23 (2023-01-06 to 2023-01-20) | 3 | +73.3% | +60.6% to +78.7% | 3 | 3 | +83.5% | 3 |
| latest print Q2 FY23 (2023-01-27 to 2023-04-14) | 12 | +58.0% | +23.0% to +77.5% | 11 | 11 | +71.2% | 10 |
| latest print Q3 FY23 (2023-04-21 to 2023-07-21) | 14 | +53.3% | +23.8% to +65.9% | 12 | 10 | +32.1% | 5 |
| latest print Q4 FY23 (2023-07-28 to 2023-10-13) | 12 | +59.7% | +39.1% to +140.3% | 12 | 10 | +24.2% | 0 |
| latest print Q1 FY24 (2023-10-20 to 2023-12-29) | 11 | +127.1% | +112.1% to +171.7% | 11 | 11 | +35.7% | 0 |

- **All three labels returned much the same:** medians of +60.6% (CHEAP), +54.5% (FAIR) and +59.1% to +116.8% (RICH, by tier). The 33 RICH dates were right once.
- **The later, dearer entries did better:** the entry price ranked the year at +0.26. The weakest returns are two-year windows that end in the fall of April 2025 (+23.0% from 2023-04-06), not entries at a high price.

## 2024 (51 dates scored of 52)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2024-01-05 to 2024-01-12) | 2 | +192.5% | +168.4% to +192.5% | 2 | 2 | +45.3% | 0 |
| class RICH, legacy tier AVOID (2024-01-19 to 2024-12-20) | 49 | +216.6% | +110.6% to +328.7% | 49 | 49 | +86.0% | 0 |
| FY24E $33.2 (2024-01-05 to 2024-07-26) | 30 | +191.4% | +110.6% to +272.3% | 30 | 30 | +65.9% | 0 |
| FY25E $29 (2024-08-02 to 2024-09-27) | 9 | +283.8% | +270.1% to +321.9% | 9 | 9 | +184.0% | 0 |
| FY25E $2.9 (2024-10-04 to 2024-12-20) | 12 | +198.9% | +141.7% to +328.7% | 12 | 12 | +249.8% | 0 |
| latest print Q1 FY24 (2024-01-05 to 2024-01-19) | 3 | +172.0% | +168.4% to +192.5% | 3 | 3 | +43.4% | 0 |
| latest print Q2 FY24 (2024-01-26 to 2024-04-19) | 13 | +153.5% | +110.6% to +209.7% | 13 | 13 | +39.8% | 0 |
| latest print Q3 FY24 (2024-04-26 to 2024-07-26) | 14 | +229.3% | +184.7% to +272.3% | 14 | 14 | +82.0% | 0 |
| latest print Q4 FY24 (2024-08-02 to 2024-10-18) | 12 | +286.6% | +265.2% to +328.7% | 12 | 12 | +206.9% | 0 |
| latest print Q1 FY25 (2024-10-25 to 2024-12-20) | 9 | +163.6% | +141.7% to +225.5% | 9 | 9 | +249.8% | 0 |

- **RICH on every date and wrong on every one.** At the 90th to 100th percentile of its own ten years the stock returned +110.6% to +328.7%; each date cleared the hurdle and beat SPY by at least 76 points. Each window also holds a drawdown of 36% to 61%.
- The split changes nothing: the nine dates before it and the three after it on the same print returned +265.2% to +328.7%.

## 2025 and 2026 (no two-year horizon yet)

| Dates | Class | Horizon | Median total return | Range | Beat SPY |
|---|---|---|---|---|---|
| 2025-01-03 to 2025-04-25 (17) | RICH 16, FAIR 1 | 1 year | +189.3% | +147.7% to +321.3% | 17 |
| 2025-05-02 to 2025-08-29 (18) | RICH | 1 year | +245.9% | +202.5% to +331.1% | 18 |
| 2025-09-05 to 2025-12-19 (16) | RICH | 1 year | +53.1% | +14.2% to +199.8% | 16 |
| 2026-01-02 to 2026-03-27 (13) | RICH | 6 months | +43.3% | +26.3% to +90.2% | 13 |
| 2026-04-02 to 2026-04-17 (3) | RICH | 6 months | +21.2% | -1.1% to +59.3% | 2 |
| 2026-04-24 to 2026-06-18 (9) | RICH | 6 months | -34.9% | -50.1% to -6.6% | 0 |

- **RICH began to work only at 62x and above:** the nine dates of the Q3 FY26 print with a six-month horizon all lost money and trailed SPY. All 26 dates since then stand above the last completed close ($181.28 on 2026-12-23).
- The close fell 60.5% from 2026-06-30 to 2026-12-15 while revenue growth and the guide went on rising.

## Across 2022-2026

- **The call held on 48 of 155 scored dates:** CHEAP on 38 of 39, FAIR on 9 of 21, RICH on 1 of 95. 150 dates cleared the hurdle and 148 beat SPY.
- **RICH had the best median** (+142.9%, against +80.5% for CHEAP and +72.5% for FAIR), and the tiers ran against their names: AVOID +216.6%, WATCHLIST +116.8%, BUY +78.7%, ACCUMULATE +64.9%.
- **The signals ranked the returns the wrong way round:** EPP gap +0.57, Ratio B +0.64, adjusted gap -0.35, and the entry price +0.52 on one share basis. Inside 2022 the price signals were right (price -0.67, EPP gap -0.44); from 2023 on the trend carried the stock past them.
- This is one rise and the start of one fall: 155 weekly dates with two-year windows are only a few independent observations, and the dates that carry the fall are not scored yet.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) CHEAP below the median multiple is the call that works on a cyclical in a rising industry; (2) a high percentile of the trailing P/E is no exit signal
  while earnings are growing into it, however long it lasts; (3) what turned RICH from wrong to right was a multiple several times its ten-year median, not one just above its top decile.

# Across 2008-2026

990 dates, 2008-01-04 to 2026-12-18; 886 have a two-year horizon (to 2024-12-20). "The same call on every date" is the share the label would have been right had it been given to every scored date. Tables: `python3 retro/tools/all_years_summary.py LRCX --tables`
(`--check` compares them with the archive). Medians of an even count are the mean of the middle two here. Prices are as traded, on two share bases since 2024-10-03.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 358 | 246 (69%) | 81% | +34.4% | +13.0 | 64% |
| FAIR | 96 | 14 (15%) | 25% | +58.0% | +30.4 | 88% |
| RICH | 432 | 46 (11%) | 19% | +65.8% | +37.1 | 88% |
| All | 886 | 306 (35%) |  | +55.5% | +27.7 | 78% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 17.82-43.76 | 52/0/0 | +7.3% | +20.8 | 14 | 47 of 52 |
| 2009 | 19.29-39.21 | 53/0/0 | +68.1% | +13.8 | 32 | 42 of 53 |
| 2010 | 33.01-52.11 | 47/5/0 | -7.7% | -38.5 | 1 | 3 of 52 |
| 2011 | 35.92-58.27 | 47/5/0 | +10.2% | -25.9 | 10 | 10 of 52 |
| 2012 | 31.78-44.62 | 29/0/23 | +85.3% | +36.2 | 38 | 15 of 52 |
| 2013 | 38.07-54.77 | 0/0/53 | +65.4% | +34.3 | 49 | 0 of 53 |
| 2014 | 50.61-84.30 | 0/0/51 | +33.9% | +21.2 | 32 | 0 of 51 |
| 2015 | 63.08-83.84 | 11/0/42 | +96.7% | +79.2 | 53 | 11 of 53 |
| 2016 | 66.05-108.06 | 0/8/44 | +114.9% | +78.5 | 51 | 0 of 52 |
| 2017 | 107.60-216.83 | 17/16/19 | +37.2% | +14.9 | 34 | 22 of 52 |
| 2018 | 127.16-224.95 | 36/12/4 | +94.2% | +70.8 | 46 | 38 of 52 |
| 2019 | 138.06-297.41 | 18/23/11 | +205.9% | +159.4 | 52 | 18 of 52 |
| 2020 | 187.89-499.98 | 2/5/46 | +42.6% | +15.6 | 35 | 16 of 53 |
| 2021 | 483.95-719.15 | 7/1/44 | +2.6% | -2.2 | 0 | 36 of 52 |
| 2022 | 314.95-729.82 | 30/11/11 | +86.1% | +50.0 | 50 | 30 of 52 |
| 2023 | 445.27-783.26 | 9/10/33 | +59.5% | +13.7 | 49 | 18 of 52 |
| 2024 | 70.05-1087.80 | 0/0/51 | +214.3% | +171.9 | 51 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 358 | +38.1% | +10.1 | 63% |
| tier ACCUMULATE | 113 | +76.6% | +52.3 | 89% |
| tier WATCHLIST | 113 | +46.1% | +23.3 | 93% |
| tier AVOID | 302 | +74.5% | +42.0 | 87% |
| price below the EPP floor | 116 | +41.5% | +14.7 | 64% |
| price above the EPP floor | 770 | +56.4% | +29.5 | 81% |
| CHEAP on the highest EPS of the history | 201 | +57.1% | +21.0 | 77% |
| CHEAP on a lower EPS | 157 | +17.1% | -2.1 | 48% |
| label holds in every robustness variant | 487 | +49.9% | +23.3 | 74% |
| label changes in some variant | 399 | +67.6% | +34.9 | 84% |

- **No label beat the same call given blindly.** CHEAP was right on 69% of its dates, against 81% had every date been called CHEAP; FAIR on 15% against 25%; RICH on 11% against 19%. Lam beat SPY over two years from 78% of all dates, by a median of 27.7 points.
- **RICH was not a warning.** Its median two-year return (+65.8%) is about twice CHEAP's (+34.4%), and AVOID's (+74.5%) about twice BUY's (+38.1%). 42 of its 46 right calls fall in 2020 and 2021; in 2022-2024 it was right once in 95.
- **Within a year the price signals ranked well, across years they did not.** The P/E percentile had the right sign in 15 of 17 years and the EPP gap in 13, yet over all dates they stand at -0.03 and +0.02: the stock rose almost throughout, so a dear date of one
  year is often a cheap one of the next. The entry price has the right sign in 15 years as well, but its figure over all dates (+0.21) mixes two share bases.
- **CHEAP needed earnings at their high.** On the highest EPS of the history it returned +57.1% and beat SPY on 77% of dates; on a lower EPS, +17.1% and 48%. The failures are 2010 and 2011, where the anchor was a peak year about to fall or a trough growth rate made everything look cheap.
- **The proxy composite was a contrary sign** in 13 of 17 years: it is highest when growth is, near the top of a cycle.
- **A date's verdict that held in every robustness variant did no better** (+49.9%) than one that changed (+67.6%).
- **The last date, 2026-12-18:** $197.18, RICH, tier ACCUMULATE, on a guide of +60.9% and a trailing multiple of 34.2x. The scored record says little about that pair: 432 RICH dates beat SPY 88% of the time, but in a stock that rose almost throughout, and the nine latest with six months behind them all lost.
- What to carry to other tickers, as hypotheses only: judge a label against the same call on every date before trusting it; read the P/E percentile against the last year or two rather than ten in a stock whose multiple trends; and treat a one-quarter guide used as a two-year growth rate as the
  weakest part of this method on a cyclical.
