# AMAT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 AMAT weekly dates from 2008-01-04 to 2013-12-31 (Applied Materials, Inc., Nasdaq: AMAT). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The batch was scored only after its point-in-time build with controls and sensitivities (d65c33aab1) and its README section with the firewall result (6721b6174f) were committed and pushed; the outcomes were computed on 2026-12-25. The same holds for 2010-2013: build c3cefdddef, README section and
sensitivities 9b0000b303, firewall result 660c161421, then the outcomes on 2026-12-25.
Every date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even
count take the upper middle value. The tables come from `python3 retro/generators/amat/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`).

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
