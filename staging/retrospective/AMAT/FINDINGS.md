# AMAT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 AMAT weekly dates from 2008-01-04 to 2026-12-18 (Applied Materials, Inc., Nasdaq: AMAT). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The batch was scored only after its point-in-time build with controls and sensitivities (d65c33aab1) and its README section with the firewall result (6721b6174f) were committed and pushed; the outcomes were computed on 2026-12-25. The same holds for 2010-2013: build c3cefdddef, README section and
sensitivities 9b0000b303, firewall result 660c161421, then the outcomes on 2026-12-25.
2014-2017: build 7e9ca60243, README section and firewall result ea9c40ef58, then the outcomes on 2026-12-25.
2018-2021: build 4608f38920 and e23165a353, README section and firewall result 64ad853e67, then the outcomes on 2026-12-25.
2022-2026: build a54f418205, README section and firewall result 9ae831c08, then the outcomes on 2026-12-25, on closes to 2026-12-24.
Every date to 2023-12-22 has its 6-month, 1-, 2- and 3-year horizons, the later ones those that have ended: two years to 2024-12-20, one year to 2025-12-19. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even
count take the upper middle value. The tables come from `python3 retro/generators/amat/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`, `2014,2015,2016,2017`, `2018,2019,2020,2021`, `2022,2023,2024,2025,2026`).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -29.9% | -39.3% to +55.3% | 6 | 3 | -30.1% | 8 |
| FY08E $1.2 (2008-01-04 to 2008-11-07) | 45 | -30.5% | -39.3% to +19.3% | 0 | 2 | -31.9% | 2 |
| FY09E $0.7 (2008-11-14 to 2008-12-26) | 7 | +36.1% | +27.4% to +55.3% | 6 | 1 | +25.9% | 6 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-08) | 6 | -21.1% | -31.1% to -6.4% | 0 | 2 | -30.7% | 2 |
| latest print Q1 FY08 (2008-02-14 to 2008-05-09) | 13 | -32.8% | -38.5% to -21.7% | 0 | 0 | -35.7% | 0 |
| latest print Q2 FY08 (2008-05-15 to 2008-08-08) | 13 | -30.9% | -34.4% to -23.6% | 0 | 0 | -31.5% | 0 |
| latest print Q3 FY08 (2008-08-14 to 2008-11-07) | 13 | -23.9% | -39.3% to +19.3% | 0 | 0 | -19.8% | 0 |
| latest print Q4 FY08 (2008-11-14 to 2008-12-26) | 7 | +36.1% | +27.4% to +55.3% | 6 | 1 | +25.9% | 6 |

- **CHEAP and BUY held on 8 of 52 dates.** The two that beat SPY early (2008-01-04 and 01-11, $16-17) still lost 6-12%. All 43 dates from 2008-01-18 to 11-07 missed ($11-21), as did 11-14; the six from 2008-11-21 to 12-26 ($8-10) held.
- **The class did not see the fall coming.** Every entry to 2008-09-19 sat through a drawdown of 49-62% (the low is $8.14 on 2008-11-20), while the model said CHEAP and BUY, robust 8 of 8, throughout.
- **The discount was to a multiple that did not return.** The model set 9-18 times peak earnings against a ten-year median of 25-32, which holds the prices of 1999-2000 and two years of tiny earnings. FY2008 brought $0.70 and FY2009 a loss.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.79 and the average price of months 12-24 at -0.96; the EPP gap at -0.71 and -0.89. Ratio B (-0.17) and the adjusted gap (-0.05) say
  little, and the proxy composite has the wrong sign (-0.33).
- Over three years no date cleared the hurdle and none beat SPY (-37.4% to +40.2%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +17.9% | -19.9% to +98.3% | 20 | 4 | +11.5% | 20 |
| FY09E $0.7 (2009-01-02 to 2009-11-06) | 45 | +24.1% | -17.8% to +98.3% | 20 | 4 | +15.9% | 20 |
| FY10E $0.7 (2009-11-13 to 2009-12-31) | 8 | -12.6% | -19.9% to +4.0% | 0 | 0 | +0.1% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-02-06) | 6 | +59.8% | +36.5% to +73.7% | 6 | 2 | +23.6% | 6 |
| latest print Q1 FY09 (2009-02-12 to 2009-05-08) | 13 | +42.0% | +27.9% to +98.3% | 12 | 2 | +17.4% | 12 |
| latest print Q2 FY09 (2009-05-14 to 2009-08-07) | 13 | +18.6% | -11.4% to +38.0% | 2 | 0 | +20.8% | 2 |
| latest print Q3 FY09 (2009-08-13 to 2009-11-06) | 13 | -13.5% | -17.8% to +8.0% | 0 | 0 | +1.8% | 0 |
| latest print Q4 FY09 (2009-11-13 to 2009-12-31) | 8 | -12.6% | -19.9% to +4.0% | 0 | 0 | +0.1% | 0 |

- **CHEAP held on 20 of 53 dates, all by 2009-05-22.** Those 20 cleared the hurdle; only four beat SPY too (2009-01-30, 02-06, 02-12 and 02-20), since the market itself returned +10.4% to +98.7% over two years.
- **Every date from 2009-05-29 missed.** The 21 entries from 2009-08-13 ($12-14) returned -19.9% to +8.0% in a market that rose.
- **The first quarter back in profit, with an outlook of +10% to +25%, marked the worst entries of the year.** BASE jumped to +37.4% a year on 2009-11-13; the eight dates from then returned -19.9% to +4.0%.
- **The price ranked them again:** Spearman -0.93 on the two-year return and -0.99 on the months 12-24 average; the EPP gap the same, on one constant anchor. The adjusted gap has the wrong sign (+0.34).
- Over three years one date cleared the hurdle (2009-02-20) and none beat SPY (-15.3% to +57.0%).

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | -5.4% | -20.3% to +15.4% | 0 | 0 | -5.3% | 0 |
| FY10E $0.7 (2010-01-08 to 2010-11-12) | 45 | -3.1% | -20.3% to +15.4% | 0 | 0 | -4.0% | 0 |
| FY11E $0.7 (2010-11-19 to 2010-12-31) | 7 | -13.1% | -15.2% to -11.2% | 0 | 0 | -14.6% | 0 |
| latest print Q4 FY09 (2010-01-08 to 2010-02-12) | 6 | +5.2% | -20.3% to +9.3% | 0 | 0 | +2.6% | 0 |
| latest print Q1 FY10 (2010-02-19 to 2010-05-14) | 13 | -2.2% | -15.8% to +8.6% | 0 | 0 | -6.2% | 0 |
| latest print Q2 FY10 (2010-05-21 to 2010-08-13) | 13 | -10.7% | -14.7% to +11.3% | 0 | 0 | -6.5% | 0 |
| latest print Q3 FY10 (2010-08-20 to 2010-11-12) | 13 | +0.5% | -10.5% to +15.4% | 0 | 0 | -1.5% | 0 |
| latest print Q4 FY10 (2010-11-19 to 2010-12-31) | 7 | -13.1% | -15.2% to -11.2% | 0 | 0 | -14.6% | 0 |

- **CHEAP and BUY failed on all 52 dates.** No date cleared the hurdle and none beat SPY; the entries ($11-15) returned -20.3% to +15.4% in a market that rose by 18 to 42 points more.
- **The rebound was already in the price of the year before.** Net sales grew 39% to 125% a quarter and the outlooks put BASE at +37% to +120% a year, yet two years later the stock was worth $10.7-13.6 with its dividends.
- **The proxy composite, at 3.0 or more from February, said nothing** (Spearman -0.09); the entry price ranked the returns again (-0.79).
- Over three years eight dates cleared the hurdle and six beat SPY (-14.5% to +59.2%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 40 | +12.0% | -19.0% to +77.3% | 14 | 10 | -11.8% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2011-07-22 to 2011-10-21) | 9 | +46.9% | +29.7% to +72.6% | 8 | 7 | +19.8% | 8 |
| class CHEAP, legacy tier WATCHLIST (2011-10-28 to 2011-11-11) | 3 | +46.2% | +45.5% to +48.7% | 3 | 3 | +13.3% | 3 |
| FY11E $0.7 (2011-01-07 to 2011-11-11) | 45 | +20.9% | -19.0% to +76.2% | 18 | 13 | -6.2% | 18 |
| FY12E $1.45 (2011-11-18 to 2011-12-30) | 7 | +68.4% | +56.9% to +77.3% | 7 | 7 | +40.0% | 7 |
| latest print Q4 FY10 (2011-01-07 to 2011-02-18) | 7 | -12.0% | -19.0% to -10.6% | 0 | 0 | -27.2% | 0 |
| latest print Q1 FY11 (2011-02-25 to 2011-05-20) | 13 | -7.5% | -14.8% to +10.6% | 0 | 0 | -23.4% | 0 |
| latest print Q2 FY11 (2011-05-26 to 2011-08-19) | 13 | +29.7% | +12.0% to +50.2% | 6 | 2 | -0.9% | 6 |
| latest print Q3 FY11 (2011-08-26 to 2011-11-11) | 12 | +52.0% | +44.1% to +76.2% | 12 | 11 | +20.1% | 12 |
| latest print Q4 FY11 (2011-11-18 to 2011-12-30) | 7 | +68.4% | +56.9% to +77.3% | 7 | 7 | +40.0% | 7 |

- **CHEAP held on 25 of 52 dates, from the summer on.** The first 20 dates, to 2011-05-20 ($14-17), all missed; the 19 from 2011-08-26 all cleared the hurdle, and 18 of them beat SPY.
- **The model was least sure when it was right.** Its only ACCUMULATE and WATCHLIST dates (12, 2011-07-22 to 11-11) held on 11. They came when the outlook turned BASE to -22.6% a year on the $0.70 anchor.
- **$1.45 replaced $0.70 on 2011-11-18,** the P/E fell from 15-18x to 7-9x, and the seven dates left in the year returned +56.9% to +77.3%.
- The proxy composite has the wrong sign (-0.88): the best quarters came before the worst returns. Over three years 32 dates cleared the hurdle and 33 beat SPY.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +95.0% | +36.8% to +135.5% | 52 | 52 | +62.0% | 52 |
| FY12E $1.45 (2012-01-06 to 2012-11-09) | 45 | +91.5% | +36.8% to +126.2% | 45 | 45 | +58.9% | 45 |
| FY13E $1.45 (2012-11-16 to 2012-12-28) | 7 | +130.7% | +120.7% to +135.5% | 7 | 7 | +86.0% | 7 |
| latest print Q4 FY11 (2012-01-06 to 2012-02-10) | 6 | +46.7% | +36.8% to +63.8% | 6 | 6 | +27.8% | 6 |
| latest print Q1 FY12 (2012-02-17 to 2012-05-11) | 13 | +64.9% | +52.0% to +82.8% | 13 | 13 | +32.8% | 13 |
| latest print Q2 FY12 (2012-05-18 to 2012-08-10) | 13 | +109.3% | +80.8% to +126.2% | 13 | 13 | +64.9% | 13 |
| latest print Q3 FY12 (2012-08-17 to 2012-11-09) | 13 | +98.5% | +89.1% to +117.5% | 13 | 13 | +75.2% | 13 |
| latest print Q4 FY12 (2012-11-16 to 2012-12-28) | 7 | +130.7% | +120.7% to +135.5% | 7 | 7 | +86.0% | 7 |

- **CHEAP and BUY held on all 52 dates,** each clearing the hurdle and beating SPY: +36.8% to +135.5%, a median of +95.0%.
- **The best entries came with the worst reports.** The seven dates after the Q4 FY12 release (a $421M goodwill impairment, a loss of $0.42, an outlook of flat to -15%) returned +120.7% to +135.5%.
- The outlooks were negative against the year before throughout (BASE -10.6% to -27.3% a year) and pointed the wrong way for the stock.
- Over three years 44 cleared the hurdle and 46 beat SPY.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 53 | +32.5% | -12.5% to +118.0% | 27 | 25 | +45.0% | 27 |
| FY13E $1.45 (2013-01-04 to 2013-11-08) | 45 | +36.9% | -12.5% to +118.0% | 27 | 25 | +48.3% | 27 |
| FY14E $1.45 (2013-11-15 to 2013-12-31) | 8 | +12.3% | +3.0% to +17.8% | 0 | 0 | +16.2% | 0 |
| latest print Q4 FY12 (2013-01-04 to 2013-02-08) | 6 | +94.1% | +79.4% to +118.0% | 6 | 6 | +67.5% | 6 |
| latest print Q1 FY13 (2013-02-15 to 2013-05-10) | 13 | +75.3% | +36.9% to +91.1% | 13 | 13 | +62.5% | 13 |
| latest print Q2 FY13 (2013-05-17 to 2013-08-09) | 13 | +34.1% | +11.3% to +44.4% | 8 | 6 | +45.5% | 8 |
| latest print Q3 FY13 (2013-08-16 to 2013-11-08) | 13 | +0.6% | -12.5% to +11.9% | 0 | 0 | +19.3% | 0 |
| latest print Q4 FY13 (2013-11-15 to 2013-12-31) | 8 | +12.3% | +3.0% to +17.8% | 0 | 0 | +16.2% | 0 |

- **CHEAP held on 27 of 53 dates, all by 2013-07-05.** Those to 2013-05-10 ($12-15) returned +36.9% to +118.0%; the 26 from 2013-07-12 ($15-18) all missed.
- **The return of growth marked the end of the good entries,** as in late 2009: BASE turned from -19.2% to +23.2% on 2013-08-16 and to +38.5% on 11-15, and those 21 dates returned -12.5% to +17.8%.
- Prices were higher on the way: the average of months 12-24 was 19.3% and 16.2% above the entry (medians) for the last two prints.
- Entry price ranks the two-year return at -0.92, the EPP gap the same. Over three years 42 cleared the hurdle and 51 beat SPY.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-10-24) | 31 | +10.6% | -11.6% to +52.2% | 5 | 12 | -4.5% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2014-06-20 to 2014-11-07) | 13 | +33.5% | +7.4% to +38.7% | 8 | 11 | -10.5% | 11 |
| class RICH, legacy tier AVOID (2014-11-14 to 2014-12-26) | 7 | +33.8% | +29.1% to +40.2% | 5 | 7 | -2.4% | 0 |
| FY14E $1.45 (2014-01-10 to 2014-11-07) | 44 | +14.4% | -11.6% to +52.2% | 13 | 23 | -6.2% | 23 |
| FY15E $0.9 (2014-11-14 to 2014-12-12) | 5 | +35.7% | +29.1% to +40.2% | 3 | 5 | +0.8% | 0 |
| FY15E $0.87 (2014-12-19 to 2014-12-26) | 2 | +33.8% | +33.5% to +33.8% | 2 | 2 | -2.5% | 0 |
| latest print Q4 FY13 (2014-01-10 to 2014-02-07) | 5 | +2.5% | -3.8% to +9.7% | 0 | 0 | +11.3% | 0 |
| latest print Q1 FY14 (2014-02-14 to 2014-05-09) | 13 | +7.1% | -11.6% to +17.3% | 0 | 2 | -4.5% | 2 |
| latest print Q2 FY14 (2014-05-16 to 2014-08-08) | 13 | +14.4% | +2.2% to +32.6% | 1 | 8 | -16.1% | 8 |
| latest print Q3 FY14 (2014-08-15 to 2014-11-07) | 13 | +36.3% | +25.8% to +52.2% | 12 | 13 | -2.4% | 13 |
| latest print Q4 FY14 (2014-11-14 to 2014-12-26) | 7 | +33.8% | +29.1% to +40.2% | 5 | 7 | -2.4% | 0 |

- **CHEAP held on 23 of 44 dates, and the later ones did better.** 12 of the 13 after the Q3 FY14 results ($20-23) cleared the hurdle and all 13 beat SPY; none of the first five did. The reason lies two years on: the entries of early 2014 were measured at the prices of early 2016.
- **The change to RICH on 2014-11-14 was wrong at once.** The seven dates to the year end returned +29.1% to +40.2% and all beat SPY. The class followed the EPS figure ($1.45 to $0.90); the price had not moved.
- The signs of the year are reversed: a higher price and a larger EPP gap went with a better two-year return (Spearman +0.54 and +0.55), and with a worse average of months 12 to 24 (-0.46 and -0.44). Every entry sat through the fall of 43.9% from March to September 2015.
- The model was least sure when it was right again: ACCUMULATE held on 11 of 13, BUY on 12 of 31. Over three years all 51 cleared the hurdle and beat SPY (+85.1% to +183.4%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 36 | +114.7% | +32.5% to +238.1% | 36 | 36 | +55.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-07-10 to 2015-11-13) | 17 | +198.2% | +139.8% to +253.9% | 17 | 17 | +137.5% | 0 |
| FY15E $0.87 (2015-01-02 to 2015-11-06) | 45 | +125.6% | +32.5% to +253.9% | 45 | 45 | +61.9% | 0 |
| FY16E $1.12 (2015-11-13 to 2015-12-31) | 8 | +199.4% | +165.7% to +235.4% | 8 | 8 | +137.1% | 0 |
| latest print Q4 FY14 (2015-01-02 to 2015-02-06) | 6 | +47.4% | +32.5% to +53.9% | 6 | 6 | +7.8% | 0 |
| latest print Q1 FY15 (2015-02-13 to 2015-05-08) | 13 | +73.7% | +45.1% to +115.0% | 13 | 13 | +25.8% | 0 |
| latest print Q2 FY15 (2015-05-15 to 2015-08-07) | 13 | +130.1% | +114.7% to +173.9% | 13 | 13 | +71.2% | 0 |
| latest print Q3 FY15 (2015-08-14 to 2015-11-06) | 13 | +222.8% | +167.9% to +253.9% | 13 | 13 | +141.9% | 0 |
| latest print Q4 FY15 (2015-11-13 to 2015-12-31) | 8 | +199.4% | +165.7% to +235.4% | 8 | 8 | +137.1% | 0 |

- **No call held, and it was the best year to buy.** All 53 dates cleared the hurdle and beat SPY, with +32.5% to +253.9% (median +135.8%), and the model said RICH on 36 and FAIR on 17.
- **The best entries came with the weakest outlooks,** as in 2012: the 21 dates from 2015-08-14 (outlooks of flat to -7% and of -2% to -9% on the quarter before, BASE from +9.5% to -2.4%) returned +165.7% to +253.9%.
- **FAIR did better than RICH** (median +198.2% against +114.7%), since it came with the lower prices: the entry price ranks the year at -0.92, the EPP gap at -0.93.
- Every date landed above XBULL's price or nearest to it. No scenario of the model held earnings of $3.17 two years on from $0.87 or $1.12.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-10-07) | 12 | +50.7% | +28.5% to +241.7% | 10 | 8 | +75.4% | 6 |
| class RICH, legacy tier AVOID (2016-01-29 to 2016-08-12) | 27 | +145.2% | +78.5% to +218.0% | 27 | 27 | +130.3% | 0 |
| class CHEAP, legacy tier WATCHLIST (2016-09-09 to 2016-11-11) | 4 | +24.1% | +16.4% to +41.5% | 1 | 1 | +77.0% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2016-10-14 to 2016-11-04) | 2 | +28.5% | +23.6% to +28.5% | 0 | 0 | +80.7% | 0 |
| class CHEAP, legacy tier BUY (2016-11-18 to 2016-12-30) | 7 | +7.4% | -4.5% to +22.1% | 0 | 0 | +46.9% | 0 |
| FY16E $1.12 (2016-01-08 to 2016-11-11) | 45 | +114.3% | +16.4% to +241.7% | 38 | 36 | +116.1% | 7 |
| FY17E $1.54 (2016-11-18 to 2016-12-30) | 7 | +7.4% | -4.5% to +22.1% | 0 | 0 | +46.9% | 0 |
| latest print Q4 FY15 (2016-01-08 to 2016-02-12) | 6 | +237.4% | +192.1% to +241.7% | 6 | 6 | +176.3% | 0 |
| latest print Q1 FY16 (2016-02-19 to 2016-05-13) | 13 | +178.8% | +145.2% to +213.7% | 13 | 13 | +143.3% | 0 |
| latest print Q2 FY16 (2016-05-20 to 2016-08-12) | 13 | +97.1% | +78.5% to +122.0% | 13 | 13 | +109.2% | 0 |
| latest print Q3 FY16 (2016-08-19 to 2016-11-11) | 13 | +31.5% | +16.4% to +50.7% | 6 | 4 | +73.9% | 7 |
| latest print Q4 FY16 (2016-11-18 to 2016-12-30) | 7 | +7.4% | -4.5% to +22.1% | 0 | 0 | +46.9% | 0 |

- **RICH failed on all 27 dates** (+78.5% to +218.0%); FAIR held on 6 of 12.
- **CHEAP held on one of 13.** It came back in the autumn, when outlooks of about 40% and more against the year before lifted BASE to +42.2% and +47.7%: the seven BUY dates from 2016-11-18 ($31-33) returned -4.5% to +22.1%, and none beat SPY.
- The order of the classes was the wrong way round: median +145.2% for RICH, +50.7% for FAIR, +18.4% for CHEAP. The proxy composite has the wrong sign (-0.77).
- Over three years all 52 cleared the hurdle and beat SPY (+58.3% to +162.7%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-12-29) | 10 | +13.0% | -0.8% to +22.7% | 0 | 0 | -12.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2017-01-27 to 2017-04-28) | 14 | +12.9% | +2.2% to +17.8% | 0 | 0 | +13.2% | 0 |
| class CHEAP, legacy tier WATCHLIST (2017-05-05 to 2017-05-05) | 1 | +8.0% | +8.0% to +8.0% | 0 | 0 | -1.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-05-12 to 2017-06-30) | 2 | +11.9% | -3.3% to +11.9% | 0 | 0 | -4.0% | 1 |
| class RICH, legacy tier AVOID (2017-05-19 to 2017-11-10) | 23 | +0.8% | -14.5% to +16.2% | 0 | 0 | -14.1% | 23 |
| class FAIR, legacy tier AVOID (2017-08-04 to 2017-08-11) | 2 | +14.1% | +12.5% to +14.1% | 0 | 0 | -7.2% | 2 |
| FY17E $1.54 (2017-01-06 to 2017-11-10) | 45 | +7.5% | -14.5% to +17.8% | 0 | 0 | -7.8% | 26 |
| FY18E $3.17 (2017-11-17 to 2017-12-29) | 7 | +14.5% | -0.8% to +22.7% | 0 | 0 | -14.3% | 0 |
| latest print Q4 FY16 (2017-01-06 to 2017-02-10) | 6 | +14.4% | +6.2% to +15.7% | 0 | 0 | +33.8% | 0 |
| latest print Q1 FY17 (2017-02-17 to 2017-05-12) | 13 | +8.0% | -3.3% to +17.8% | 0 | 0 | +8.7% | 0 |
| latest print Q2 FY17 (2017-05-19 to 2017-08-11) | 13 | +3.7% | -14.5% to +15.0% | 0 | 0 | -9.9% | 13 |
| latest print Q3 FY17 (2017-08-18 to 2017-11-10) | 13 | +1.9% | -5.3% to +16.2% | 0 | 0 | -21.9% | 13 |
| latest print Q4 FY17 (2017-11-17 to 2017-12-29) | 7 | +14.5% | -0.8% to +22.7% | 0 | 0 | -14.3% | 0 |

- **The one year in which RICH was right: 23 of 23.** No date of the year cleared the hurdle or beat SPY over two years (-14.5% to +22.7%), so all 25 CHEAP dates failed.
- **The $3.17 of FY2017 turned RICH to CHEAP on 2017-11-17 near the high** ($51-58): the seven dates returned -0.8% to +22.7%, and none beat SPY.
- **The entry price ranks the average of months 12 to 24 at -0.98,** the two-year return hardly (-0.29): the stock fell by 52.9% to 2018-12-24 and recovered in 2019.
- Over three years 19 cleared the hurdle and 36 beat SPY.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2018-01-05 to 2018-12-28) | 52 | +33.9% | -29.1% to +190.7% | 26 | 32 | +14.0% | 32 |
| FY18E $3.17 (2018-01-05 to 2018-11-09) | 45 | +24.3% | -29.1% to +112.9% | 19 | 25 | +5.1% | 25 |
| FY19E $3.23 (2018-11-16 to 2018-12-28) | 7 | +167.4% | +115.1% to +190.7% | 7 | 7 | +78.5% | 7 |
| latest print Q4 FY17 (2018-01-05 to 2018-02-09) | 6 | +17.4% | +11.2% to +31.5% | 0 | 1 | -11.9% | 1 |
| latest print Q1 FY18 (2018-02-16 to 2018-05-11) | 13 | -6.4% | -29.1% to +24.3% | 0 | 0 | -8.3% | 0 |
| latest print Q2 FY18 (2018-05-18 to 2018-08-10) | 13 | +31.5% | +9.8% to +41.2% | 6 | 11 | +13.3% | 11 |
| latest print Q3 FY18 (2018-08-17 to 2018-11-09) | 13 | +57.9% | +48.7% to +112.9% | 13 | 13 | +48.3% | 13 |
| latest print Q4 FY18 (2018-11-16 to 2018-12-28) | 7 | +167.4% | +115.1% to +190.7% | 7 | 7 | +78.5% | 7 |

- **CHEAP held on 32 of 52: two of the 22 dates to 2018-06-01 ($48-62), then all 30 from 06-08 ($30-51).** The class, the tier and the text were the same throughout.
- **The entry price ranks the outcomes almost perfectly:** Spearman -0.94 on the two-year return and -0.99 on the average of months 12 to 24. The P/E on its own range (-0.93) and the EPP gap (-0.94) say the same, because the anchor hardly moves in the year.
- **The outlook had the wrong sign again.** BASE ranks the return at -0.94: the dates at +28% a year (February to May) returned -29% to +24%, those at -8.8% (from 2018-11-16) more than doubled.
- The adjusted gap says nothing (-0.06). Over three years all 52 cleared the hurdle and beat SPY (+68.5% to +408.3%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-05-31) | 15 | +193.6% | +161.8% to +261.5% | 15 | 15 | +77.9% | 15 |
| class FAIR, legacy tier BUY (2019-04-05 to 2019-10-18) | 24 | +204.9% | +149.6% to +241.5% | 24 | 24 | +115.5% | 0 |
| class RICH, legacy tier BUY (2019-07-19 to 2019-11-08) | 6 | +176.2% | +146.8% to +202.3% | 6 | 6 | +112.6% | 0 |
| class RICH, legacy tier AVOID (2019-11-15 to 2019-12-27) | 5 | +154.7% | +137.5% to +169.0% | 5 | 5 | +113.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-11-22 to 2019-12-06) | 2 | +166.6% | +163.6% to +166.6% | 2 | 2 | +124.0% | 0 |
| FY19E $3.23 (2019-01-04 to 2019-11-08) | 45 | +193.6% | +146.8% to +261.5% | 45 | 45 | +108.0% | 15 |
| FY20E $2.86 (2019-11-15 to 2019-12-27) | 7 | +163.6% | +137.5% to +169.0% | 7 | 7 | +113.9% | 0 |
| latest print Q4 FY18 (2019-01-04 to 2019-02-08) | 6 | +180.2% | +161.8% to +193.6% | 6 | 6 | +77.0% | 6 |
| latest print Q1 FY19 (2019-02-15 to 2019-05-10) | 13 | +208.2% | +184.6% to +236.4% | 13 | 13 | +79.7% | 7 |
| latest print Q2 FY19 (2019-05-17 to 2019-08-09) | 13 | +213.8% | +172.7% to +261.5% | 13 | 13 | +115.4% | 2 |
| latest print Q3 FY19 (2019-08-16 to 2019-11-08) | 13 | +174.7% | +146.8% to +194.8% | 13 | 13 | +122.1% | 0 |
| latest print Q4 FY19 (2019-11-15 to 2019-12-27) | 7 | +163.6% | +137.5% to +169.0% | 7 | 7 | +113.9% | 0 |

- **Every date cleared the hurdle and beat SPY over two years** (+137.5% to +261.5%), so the 15 CHEAP calls held and none of the 26 FAIR and 11 RICH did. FAIR did best (median +204.9% on its BUY dates), CHEAP came second.
- **The class weakened while the stock had hardly started:** CHEAP at $34-40, FAIR at $41-57, RICH at $48-62. The falling outlooks set BASE at -5% to -21% a year, and the next year's sales grew by 18%.
- The dates on which BASE was lowest (-20.8% and -18.1%) returned the most (median +208% and +214%).
- Over three years 51 cleared the hurdle and all 52 beat SPY.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 24 | +67.7% | +15.1% to +168.6% | 18 | 24 | +109.6% | 0 |
| class RICH, legacy tier WATCHLIST (2020-02-21 to 2020-11-20) | 11 | +54.4% | +21.8% to +134.1% | 10 | 11 | +99.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-03-06 to 2020-10-02) | 3 | +48.1% | +44.0% to +120.8% | 3 | 3 | +111.4% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-04-03) | 4 | +208.3% | +146.6% to +260.6% | 4 | 4 | +226.6% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2020-04-09 to 2020-09-18) | 4 | +139.3% | +61.7% to +145.6% | 4 | 4 | +177.8% | 4 |
| class FAIR, legacy tier WATCHLIST (2020-04-17 to 2020-06-12) | 5 | +112.5% | +83.5% to +116.5% | 5 | 5 | +149.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2020-04-24 to 2020-05-15) | 2 | +121.6% | +118.5% to +121.6% | 2 | 2 | +165.0% | 2 |
| FY20E $2.86 (2020-01-03 to 2020-11-06) | 45 | +94.1% | +21.8% to +260.6% | 44 | 45 | +116.9% | 10 |
| FY21E $3.92 (2020-11-13 to 2020-12-31) | 8 | +23.9% | +15.1% to +54.4% | 2 | 8 | +30.1% | 0 |
| latest print Q4 FY19 (2020-01-03 to 2020-02-07) | 6 | +146.3% | +123.5% to +168.6% | 6 | 6 | +116.9% | 0 |
| latest print Q1 FY20 (2020-02-14 to 2020-05-08) | 13 | +134.1% | +100.0% to +260.6% | 13 | 13 | +165.0% | 7 |
| latest print Q2 FY20 (2020-05-15 to 2020-08-07) | 13 | +70.8% | +44.5% to +118.5% | 13 | 13 | +119.0% | 1 |
| latest print Q3 FY20 (2020-08-14 to 2020-11-06) | 13 | +52.8% | +21.8% to +79.0% | 12 | 13 | +100.7% | 2 |
| latest print Q4 FY20 (2020-11-13 to 2020-12-31) | 8 | +23.9% | +15.1% to +54.4% | 2 | 8 | +30.1% | 0 |

- **All ten CHEAP dates held** (+61.7% to +260.6%): the eight of the March low and the weeks after it ($38-52) and two in September ($55-56). Six of the eight fall after the outlook was withdrawn.
- **RICH failed on all 38.** At $58-89 it still beat SPY on every date: the anchor of $2.86 was followed by $3.92 and $6.40.
- The entry price ranks the two-year return at -0.69 and the average of months 12 to 24 at -0.94. The last eight dates ($73-89, on $3.92) are the weakest: two cleared the hurdle.
- Over three years all 53 cleared the hurdle and beat SPY.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-11-12) | 45 | +1.4% | -16.2% to +21.1% | 0 | 20 | -16.3% | 25 |
| class RICH, legacy tier WATCHLIST (2021-11-19 to 2021-12-31) | 4 | +4.4% | -1.8% to +5.7% | 0 | 3 | -15.3% | 1 |
| class RICH, legacy tier ACCUMULATE (2021-11-26 to 2021-12-17) | 3 | +6.5% | +5.5% to +12.3% | 0 | 3 | -10.9% | 0 |
| FY21E $3.92 (2021-01-08 to 2021-11-12) | 45 | +1.4% | -16.2% to +21.1% | 0 | 20 | -16.3% | 25 |
| FY22E $6.4 (2021-11-19 to 2021-12-31) | 7 | +5.5% | -1.8% to +12.3% | 0 | 6 | -15.3% | 1 |
| latest print Q4 FY20 (2021-01-08 to 2021-02-12) | 6 | +11.2% | +0.0% to +21.1% | 0 | 3 | +5.6% | 3 |
| latest print Q1 FY21 (2021-02-19 to 2021-05-14) | 13 | -5.5% | -16.2% to +8.5% | 0 | 2 | -18.9% | 11 |
| latest print Q2 FY21 (2021-05-21 to 2021-08-13) | 13 | +3.6% | -2.2% to +13.0% | 0 | 5 | -20.3% | 8 |
| latest print Q3 FY21 (2021-08-20 to 2021-11-12) | 13 | +7.3% | -7.4% to +15.0% | 0 | 10 | -14.7% | 3 |
| latest print Q4 FY21 (2021-11-19 to 2021-12-31) | 7 | +5.5% | -1.8% to +12.3% | 0 | 6 | -15.3% | 1 |

- **RICH held on 26 of 52,** at $96-157. No date cleared the hurdle (-16.2% to +21.1%), and 26 beat SPY by a little: a call to stay away was right in kind, if not always by the test.
- It held best on the dates after the Q1 FY21 print (11 of 13, $113-142) and worst after the Q3 and Q4 prints (4 of 20), although those stand higher.
- **The adjusted gap has the right sign for once** (+0.66 on the two-year return, +0.81 on the average of months 12 to 24).
- Over three years 30 cleared the hurdle and 43 beat SPY.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-01-07) | 1 | +0.3% | +0.3% to +0.3% | 0 | 0 | -11.5% | 1 |
| class RICH, legacy tier AVOID (2022-01-14 to 2022-01-14) | 1 | -8.1% | -8.1% to -8.1% | 0 | 0 | -19.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2022-01-21 to 2022-03-25) | 6 | +50.3% | +25.7% to +53.8% | 4 | 6 | +4.9% | 2 |
| class FAIR, legacy tier BUY (2022-01-28 to 2022-11-11) | 4 | +72.9% | +27.7% to +86.9% | 3 | 4 | +37.0% | 1 |
| class CHEAP, legacy tier BUY (2022-03-04 to 2022-12-30) | 40 | +96.3% | +62.7% to +189.3% | 40 | 40 | +84.1% | 40 |
| FY22E $6.4 (2022-01-07 to 2022-11-11) | 45 | +87.7% | -8.1% to +189.3% | 40 | 43 | +63.7% | 38 |
| FY23E $7.44 (2022-11-18 to 2022-12-30) | 7 | +67.5% | +62.7% to +75.1% | 7 | 7 | +85.8% | 7 |
| latest print Q4 FY21 (2022-01-07 to 2022-02-11) | 6 | +26.0% | -8.1% to +42.0% | 1 | 4 | +1.3% | 5 |
| latest print Q1 FY22 (2022-02-18 to 2022-05-13) | 13 | +68.5% | +47.0% to +88.1% | 13 | 13 | +17.6% | 9 |
| latest print Q2 FY22 (2022-05-20 to 2022-08-12) | 13 | +122.2% | +68.2% to +178.0% | 13 | 13 | +68.9% | 12 |
| latest print Q3 FY22 (2022-08-19 to 2022-11-11) | 13 | +114.0% | +72.9% to +189.3% | 13 | 13 | +110.6% | 12 |
| latest print Q4 FY22 (2022-11-18 to 2022-12-30) | 7 | +67.5% | +62.7% to +75.1% | 7 | 7 | +85.8% | 7 |

- **The best year of the series for the class:** all 40 CHEAP dates cleared the hurdle and beat SPY (+62.7% to +189.3%), and both RICH dates of January held. The seven FAIR dates that failed did so by beating SPY too well.
- **The entry price ranks the outcomes:** Spearman -0.85 on the two-year return, -0.96 on the average of months 12 to 24. Ratio B says the same (-0.75, -0.98).
- **The outlook had the wrong sign again** (BASE -0.66). The best date, 2022-10-14 at $75 (+189.3%), is the first after the outlook was cut for the export rules; the next four lie in June and July, on an outlook near zero growth (+162.5% to +178.0%).
- The variants agreed on 26 dates and 25 of them held; of the 26 split ones 20 held.
- Drawdowns inside the two years ran from -30% to -55%. Over three years 32 of the 52 cleared the hurdle and 34 beat SPY.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-04-28) | 13 | +51.3% | +13.4% to +77.6% | 10 | 7 | +71.7% | 10 |
| class FAIR, legacy tier BUY (2023-03-03 to 2023-11-03) | 15 | +47.2% | +20.4% to +78.6% | 10 | 6 | +33.0% | 10 |
| class RICH, legacy tier BUY (2023-05-26 to 2023-12-08) | 17 | +29.3% | +14.4% to +83.8% | 8 | 5 | +23.8% | 9 |
| class RICH, legacy tier ACCUMULATE (2023-07-28 to 2023-12-29) | 7 | +58.1% | +6.4% to +64.3% | 4 | 4 | +15.2% | 3 |
| FY23E $7.44 (2023-01-06 to 2023-11-10) | 45 | +35.0% | +6.4% to +78.6% | 25 | 15 | +33.6% | 32 |
| FY24E $8.11 (2023-11-17 to 2023-12-29) | 7 | +63.4% | +55.8% to +83.8% | 7 | 7 | +18.5% | 0 |
| latest print Q4 FY22 (2023-01-06 to 2023-02-10) | 6 | +62.4% | +51.3% to +77.6% | 6 | 6 | +79.3% | 6 |
| latest print Q1 FY23 (2023-02-17 to 2023-05-12) | 13 | +32.0% | +13.4% to +54.0% | 6 | 2 | +66.2% | 6 |
| latest print Q2 FY23 (2023-05-19 to 2023-08-11) | 13 | +28.7% | +18.0% to +43.4% | 5 | 1 | +29.1% | 9 |
| latest print Q3 FY23 (2023-08-18 to 2023-11-10) | 13 | +50.3% | +6.4% to +78.6% | 8 | 6 | +23.2% | 11 |
| latest print Q4 FY23 (2023-11-17 to 2023-12-29) | 7 | +63.4% | +55.8% to +83.8% | 7 | 7 | +18.5% | 0 |

- **A call held on 32 of 52, close to chance.** CHEAP held on 10 of 13; the three misses (2023-04-06, 04-14 and 04-21 at $113-114) end in the low of April 2025.
- **The end date decided more than the entry.** The entry price does not rank the two-year return (0.00) and ranks the average of months 12 to 24 at -0.98. Two-year returns run from +6.4% to +83.8%.
- RICH held on 12 of 24: on 12 of the 17 dates before the Q4 FY23 release and on none of the seven after it.
- Over three years 51 dates have a result: all cleared the hurdle and beat SPY (+82.5% to +403.6%).

## 2024 (51 dates, to 2024-12-20)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-01-12) | 2 | +105.3% | +93.0% to +105.3% | 2 | 2 | +26.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-01-19 to 2024-12-06) | 4 | +96.7% | +88.1% to +97.2% | 4 | 4 | +18.0% | 0 |
| class RICH, legacy tier WATCHLIST (2024-02-09 to 2024-11-29) | 10 | +114.7% | +75.2% to +181.2% | 10 | 10 | +114.7% | 0 |
| class RICH, legacy tier AVOID (2024-02-16 to 2024-11-08) | 32 | +110.9% | +59.7% to +183.9% | 32 | 32 | +24.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2024-11-15 to 2024-12-20) | 3 | +103.0% | +85.2% to +121.6% | 3 | 3 | +146.9% | 0 |
| FY24E $8.11 (2024-01-05 to 2024-11-08) | 45 | +109.3% | +59.7% to +183.9% | 45 | 45 | +26.1% | 0 |
| FY25E $8.61 (2024-11-15 to 2024-12-20) | 6 | +88.1% | +75.2% to +121.6% | 6 | 6 | +144.2% | 0 |
| latest print Q4 FY23 (2024-01-05 to 2024-02-09) | 6 | +96.7% | +79.7% to +105.3% | 6 | 6 | +18.0% | 0 |
| latest print Q1 FY24 (2024-02-16 to 2024-05-10) | 13 | +79.5% | +59.7% to +111.0% | 13 | 13 | +10.3% | 0 |
| latest print Q2 FY24 (2024-05-17 to 2024-08-09) | 13 | +150.1% | +97.3% to +183.9% | 13 | 13 | +26.6% | 0 |
| latest print Q3 FY24 (2024-08-16 to 2024-11-08) | 13 | +138.5% | +75.2% to +169.2% | 13 | 13 | +96.7% | 0 |
| latest print Q4 FY24 (2024-11-15 to 2024-12-20) | 6 | +88.1% | +75.2% to +121.6% | 6 | 6 | +144.2% | 0 |

- **No call held.** All 48 RICH and all 3 FAIR dates cleared the hurdle and beat SPY, by 25 to 138 points. Prices of $149-243 stood at 18 to 30 times the last year's EPS; two years later the stock traded at up to about $600 on EPS of $12.62 and outlooks 50% above the year before.
- The highest entries did as well as the lowest: $243 on 2024-07-12 returned +149.0%, $149 on 2024-01-05 +93.0%. The entry price ranks the return at +0.22.
- On the way the stock fell by 41% to 60% from its highs inside the window. On the average of months 12 to 24 the entry price ranks at -0.40.
- The robustness flag did not warn: 45 of the 51 dates were unanimous, and all of those were wrong.

## 2024-12-27 to 2026-12-18 (104 dates; no two-year horizon yet)

- **After one year** 52 dates have a result (2024-12-27 to 2025-12-19), and all beat SPY by 13 points or more: CHEAP 8 dates, +109.8% to +190.1%; FAIR 18, +58.1% to +265.3%; RICH 26, +20.3% to +243.2%. The eight CHEAP dates are those of the low of spring 2025 ($127-156).
- The 45 RICH dates of 2026 ($269-627) and the six FAIR ones after them ($303-371) have no one-year result. The highest closes, near $627 in June 2026, were followed by about $300 in December.
- The last date, 2026-12-18 at $328.26, is FAIR with tier BUY, on an outlook 58% above the year-ago quarter.

## Across 2008-2009

- **One class for two years, and mostly wrong.** CHEAP and BUY on all 105 dates; the call held on 28, the hurdle was cleared on 26, SPY beaten on 7. Two-year returns ran from -39.3% to +98.3%, and the entry price alone ranks them at -0.95.
- **BULL never came near.** The BULL price rests on a 75th-percentile multiple near 50x. No two-year price reached more than 0.44 times it; prices landed nearest BASE on 65 dates and BEAR on 40.
- **The robustness flag was right this time.** On the 28 dates on which a variant read RICH (2009-04-17, 05-01 and 05-14 to 11-06) three cleared the hurdle and none beat SPY. On the 77 on which all eight agreed, 23 cleared it.
- **The history's length is what the class turned on** (45 classes move if GAAP drops the years to FY2003, 76-77 on a short P/E window). These readings were not scored, and the choice must not be revisited because of this page.
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) a ten-year P/E window that spans a bubble and a trough in earnings makes a cyclical stock CHEAP at almost any price;
  (2) for a cyclical supplier, a low multiple of peak earnings is weak evidence before the downturn's first loss quarters; (3) once anchor and window stand still, only price-driven measures rank the outcomes.

## Across 2008-2013

- **One class for six years.** CHEAP on all 314 dates. The call held on 132 (42%), the hurdle was cleared on 130 and SPY beaten on 104; the median two-year return is +12.3%, 16.3 points behind SPY. A label that never changes cannot separate good entries from bad ones.
- **In 2010-2013 alone it held on 104 of 209,** none in 2010 and all in 2012. The stock's cycle made the difference, not the model: the text and the class were the same.
- **The gap to the EPP floor separated the dates better than the class** within 2010-2013 (Spearman -0.85 on the two-year return, -0.92 on the average of months 12-24). Much of that is one step, the change of the anchor from $0.70 to $1.45 on 2011-11-18.
- **The largest judgement call of the range was right by outcome.** With FY2012 and FY2013 kept out, the 60 dates from 2012-11-16 are CHEAP, and 34 of them held (every one to 2013-07-05); at the reported $0.09 and $0.21 they would be RICH. This was not known to the rule, which came from other tickers,
  and it must not be used to defend or change it. The 26 that missed are the later ones.
- **Growth had the wrong sign.** The months with the highest outlooks and proxy scores (late 2009 to early 2011, late 2013) had the worst returns, and those with falling sales the best (proxy composite -0.73 in 2010-2013).
- **BULL was not reached.** The two-year price came to at most 0.86 times it (2011-10-14); prices landed nearest BASE on 182 dates, BEAR on 123 and BULL on 9.
- **The robustness flag:** of the 30 split dates of 2011, 11 held (37%); of the 179 on which all eight variants agreed, 93 (52%).
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) for a cyclical supplier the sign of the growth outlook works as a contrary signal; (2) a class anchored on a past peak year pays once the P/E on that peak is in single digits,
  and not at 15-20x; (3) a goodwill impairment quarter is nearer the low than the high.

## Across 2008-2017

- **The first range with three classes, and they ranked the dates the wrong way round.** Over 2014-2017 the median two-year return was +13.6% on the 82 CHEAP dates, +80.4% on the 93 RICH and +173.9% on the 33 FAIR; the calls held on 24, 23 and 9. Of all 522 dates 188 held (36%).
- **The stale anchor did better than the fresh ones.** On $1.45, 26 to 36 months old, 23 of 44 CHEAP calls held. On each year's own EPS one of 38 did. At reported EPS the 44 would have been RICH, and 23 of them beat SPY. The rule that kept them CHEAP came from other tickers, and this must not be used to defend or change it.
- **CHEAP needed a boom to appear.** After November 2014 it came only while outlooks stood about 40% and more above weak quarters of the year before (September 2016 to May 2017), or when a record year entered as the anchor (November 2017). 37 of those 38 dates failed.
- **RICH punished a trough.** It rests on $0.87 and $1.12 before earnings more than doubled: 70 of its 93 dates beat SPY. It was right only on the 23 dates of 2017 with BASE falling from +46.6% to +33.0% and +21.8%.
- **Growth had the wrong sign in every range so far.** The proxy composite ranks the two-year return at -0.77 in 2014-2017 (-0.73 in 2010-2013). From 2014-11-14 the entry price alone ranks it at -0.94, over a rise from $15 to $58.
- **The robustness flag said little:** 29 of the 115 split dates held (25%), 27 of the 93 on which all variants agreed (29%).
- **BULL was passed for the first time:** up to 2.47 times its price (2016-03-11). 90 dates landed nearest XBULL.
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) one quarter's outlook carried through two years makes a cyclical supplier CHEAP late in the upswing and RICH before it; (2) the change of an EPS anchor moves the class more than the price does,
  and in the wrong direction at a trough and at a peak; (3) within one anchor the entry price says more than any score.

## Across 2008-2021

- **The first range in which CHEAP paid:** 57 of its 77 dates held in 2018-2021, with a median two-year return of +57.9%. The other classes did not mean what they say: all 31 FAIR dates beat SPY by more (median +192.4%), and 75 of the 101 RICH dates beat it too. RICH held only in 2021.
- **Of all 731 dates 271 held (37%):** CHEAP 213 of 473, RICH 49 of 194, FAIR 9 of 64. Median excess over SPY: CHEAP -7.2 points, RICH +28.7, FAIR +144.4. Over fourteen years the order of the classes is still the wrong way round.
- **The growth outlook has had the wrong sign in every range.** BASE ranks the two-year return at -0.88 in 2018-2021 and -0.43 over all years. The proxy composite is negative in 2018, 2019 and 2020 (-0.39 to -0.71) and positive in 2021 alone.
- **The entry price against a standing anchor stays the best ranking:** -0.91 on the 45 dates of 2018 at $3.17, -0.45 and -0.64 at $2.86 and $3.92, but -0.09 at $3.23, when everything rose.
- **The robustness flag was right in this range:** 74 of the 134 dates on which all variants agreed held (55%), 9 of the 75 split ones (12%). In 2014-2017 it said little.
- **The Tax Act year:** at $4.27 in place of $3.23, 27 dates of 2019 and 2020 would have turned to CHEAP, and every date of those years beat SPY. This was not known to the rule, and it must not be used to change it.
- BULL was passed often: up to 2.22 times its price (2020-01-17). Prices landed nearest BULL on 117 dates, BASE on 62, XBULL on 16 and BEAR on 14.
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) for a cyclical supplier a next-quarter outlook below the year before is a better time to buy than one above it; (2) a robust CHEAP near the low of its own P/E range is worth more than CHEAP in the middle of it;
  (3) RICH on a trailing anchor during an upswing says little until the percentile stays above 95 for months.

## Across 2022-2026 (155 dates with a two-year horizon)

- **CHEAP paid once more, and nothing else worked.** CHEAP held on 50 of 53 (median +77.6%), FAIR on 13 of 28, RICH on 14 of 74, for 77 of 155 in all. 57 of the 74 RICH dates beat SPY.
- **RICH on a trailing anchor missed a change of level.** The median P/E stood at 16-17x while the market paid 20 to 70. EPS of $8.11 and $8.61 looked high against the decade and was followed by $12.62.
- **The largest judgement call helped in 2022:** at BASE's rate for BULL and XBULL 31 dates of 2022 would have left CHEAP or FAIR for a dearer class, and every CHEAP date of that year held. This was not known to the rule, and it must not be used to defend or change it.
- **The growth outlook was a contrary signal only in 2022** (BASE -0.66); in 2023 and 2024 it had the right sign (+0.33, +0.40). The proxy composite stayed on the wrong side in all three, if only just in 2024 (-0.49, -0.13, -0.03).
- **The robustness flag said nothing:** 42 of the 100 unanimous dates held (42%), 35 of the 55 split ones (64%).
- BULL was passed often: up to 2.48 times its price (2024-06-28). Prices landed nearest BULL on 82 dates, BASE on 44, XBULL on 29, BEAR on none.
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) for a cyclical supplier CHEAP is worth most when the price has fallen by about half and the outlook has just been cut; (2) RICH against a ten-year P/E window fails when the industry's demand moves to a new level,
  and unanimity among the variants does not show it; (3) after such a rise the class turns milder (FAIR in November 2026) because the anchor and the outlook jump, not because the stock is cheap: the case to watch.

## Across 2008-2026

- **The call held on 348 of 886 scored dates (39%),** and every label did worse than the same call made on every date: CHEAP 50% against 62%, FAIR 24% against 30%, RICH 24% against 38%. The labels added nothing over nineteen years. The stock did: 509 of the 886 dates beat SPY, and over three years 613 of 834, with a median of +85.1%.
- **The classes stand in the wrong order:** median excess over SPY -3.5 points for CHEAP, +34 for RICH, +104 for FAIR. Much of it is the years: CHEAP was the only class from 2008 to 2013, before the stock's long rise.
- **Within a year the price ranks well, across years it does not.** The entry price ranks the two-year return with the right sign in 15 of 17 years and at +0.15 over all dates; so do the P/E percentile and the gap to the floor. A low price against the same year's other prices is the only signal that lasted.
- **The proxy composite had the wrong sign in 15 of 17 years** (all but 2012 and 2021; -0.32 over all dates). For this company the growth outlook inside it is a contrary signal.
- **CHEAP on a peak EPS did not fail here:** with the EPS in use the highest of the history CHEAP held on 208 of 353 (59%), with a lower one on 55 of 173 (32%). RICH on a lower EPS held on none of 105.
- **The robustness flag has some value:** 45% of the unanimous dates held, 29% of the split ones, though 2024 shows its limit.
- **Practical reading, for the live model to test elsewhere, not a rule:** the useful calls were CHEAP near the low of a downturn (2012, 2018 from June, March 2020, 2022, spring 2025, the last on one-year results only). RICH was a poor reason to sell and FAIR carried no information.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 526 | 263 (50%) | 62% | +24.1% | -3.5 | 44% |
| FAIR | 92 | 22 (24%) | 30% | +149.7% | +103.8 | 82% |
| RICH | 268 | 63 (24%) | 38% | +59.7% | +34.1 | 75% |
| All | 886 | 348 (39%) |  | +38.7% | +7.5 | 57% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 8.35-21.10 | 52/0/0 | -29.9% | -18.4 | 6 | 8 of 52 |
| 2009 | 8.70-14.00 | 53/0/0 | +17.9% | -25.0 | 20 | 20 of 53 |
| 2010 | 10.68-14.55 | 52/0/0 | -5.6% | -30.7 | 0 | 0 of 52 |
| 2011 | 10.16-16.73 | 52/0/0 | +29.1% | -3.8 | 25 | 25 of 52 |
| 2012 | 10.01-12.99 | 52/0/0 | +94.9% | +52.0 | 52 | 52 of 52 |
| 2013 | 11.71-18.05 | 53/0/0 | +32.5% | -1.2 | 27 | 27 of 53 |
| 2014 | 16.82-25.19 | 44/0/7 | +17.8% | +5.4 | 18 | 23 of 51 |
| 2015 | 14.60-25.13 | 0/17/36 | +135.8% | +115.3 | 53 | 0 of 53 |
| 2016 | 16.06-32.90 | 13/12/27 | +92.8% | +59.0 | 38 | 7 of 52 |
| 2017 | 32.04-57.91 | 25/4/23 | +8.1% | -14.3 | 0 | 26 of 52 |
| 2018 | 30.31-61.61 | 52/0/0 | +32.7% | +15.1 | 26 | 32 of 52 |
| 2019 | 33.70-62.06 | 15/26/11 | +187.8% | +137.3 | 52 | 15 of 52 |
| 2020 | 37.99-88.84 | 10/5/38 | +70.8% | +44.1 | 46 | 10 of 53 |
| 2021 | 95.56-157.36 | 0/0/52 | +2.7% | +0.1 | 0 | 26 of 52 |
| 2022 | 74.82-167.00 | 40/10/2 | +86.1% | +51.7 | 47 | 45 of 52 |
| 2023 | 104.27-162.07 | 13/15/24 | +39.5% | -4.2 | 32 | 32 of 52 |
| 2024 | 149.00-243.40 | 0/3/48 | +106.7% | +65.1 | 51 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 542 | +32.5% | -3.2 | 46% |
| tier ACCUMULATE | 68 | +35.0% | +11.1 | 66% |
| tier WATCHLIST | 74 | +107.1% | +63.9 | 84% |
| tier AVOID | 202 | +63.5% | +37.0 | 75% |
| price below the EPP floor | 232 | +35.0% | -3.3 | 45% |
| price above the EPP floor | 654 | +43.7% | +15.7 | 62% |
| CHEAP on the highest EPS of the history | 353 | +36.3% | +6.5 | 58% |
| CHEAP on a lower EPS | 173 | +8.1% | -23.2 | 17% |
| label holds in every robustness variant | 583 | +32.7% | +2.6 | 54% |
| label changes in some variant | 303 | +54.0% | +25.2 | 65% |
