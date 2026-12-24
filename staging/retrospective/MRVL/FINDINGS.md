# MRVL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 MRVL weekly dates from 2008-01-04 to 2026-12-18 (Marvell Technology Group Ltd., from April 2021 Marvell Technology, Inc., Nasdaq: MRVL). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
Each batch was scored only after its point-in-time build, controls and sensitivities (ffac8bb870; 44767f797a for 2010-2013; 6ddeebe28f for 2014-2017; 49aa6a3616 for 2018-2021; 6967789635 for 2022-2026) and its README section with the firewall result (18c6c98393; c562551746; 27a1d31172; d9f5e66321; 5a72f44bd9) were committed and pushed; the outcomes were computed on 2026-12-24. Dates to 2023-12-22 have
their 6-month, 1-, 2- and 3-year horizons, those to 2024-12-20 two years, those to 2025-12-19 one. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss both, FAIR should land within 15 points of SPY.
Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/mrvl/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`, `2014,2015,2016,2017`, `2018,2019,2020,2021`, `2022,2023,2024,2025,2026`).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +70.8% | -8.6% to +293.2% | 37 | 52 | +27.0% | 52 |
| FY08E $0.32 (2008-01-04 to 2008-02-29) | 9 | +70.8% | +45.4% to +95.4% | 9 | 9 | +21.1% | 9 |
| FY09E $0.32 (2008-03-07 to 2008-12-26) | 43 | +68.8% | -8.6% to +293.2% | 28 | 43 | +33.7% | 43 |
| latest print Q3 FY08 (2008-01-04 to 2008-02-29) | 9 | +70.8% | +45.4% to +95.4% | 9 | 9 | +21.1% | 9 |
| latest print Q4 FY08 (2008-03-07 to 2008-05-23) | 12 | +79.9% | +22.0% to +97.1% | 11 | 12 | +33.2% | 12 |
| latest print Q1 FY09 (2008-05-30 to 2008-08-22) | 13 | +5.9% | -8.6% to +11.4% | 0 | 13 | +11.8% | 13 |
| latest print Q2 FY09 (2008-08-29 to 2008-11-28) | 14 | +139.6% | +17.4% to +293.2% | 13 | 14 | +158.4% | 14 |
| latest print Q3 FY09 (2008-12-04 to 2008-12-26) | 4 | +197.7% | +164.5% to +258.6% | 4 | 4 | +189.2% | 4 |

- **CHEAP held on all 52 dates, and 37 cleared the hurdle.** The 15 that did not are 2008-05-16 and the 14 from 2008-05-30 to 08-29, bought at $14-18; they returned -8.6% to +22.0% and still beat SPY.
- **The class did not see the fall coming.** Entries to 2008-09-19 sat through a drawdown of 57-73%, with the model on CHEAP and BUY, robust 8 of 8, throughout.
- **The price ranked the outcomes:** Spearman -0.96 on the two-year return and -0.91 on the average price of months 12-24; the EPP gap -0.87 and -0.97. The adjusted gap (+0.02) and the proxy composite (+0.13) say nothing.
- Over three years 22 of 52 cleared the hurdle and 36 beat SPY (-23.3% to +181.4%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-27) | 42 | +36.6% | -16.1% to +246.6% | 22 | 12 | +58.1% | 22 |
| class FAIR, legacy tier BUY (2009-08-21 to 2009-11-13) | 6 | -5.8% | -17.9% to -2.7% | 0 | 0 | +5.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-12-04 to 2009-12-11) | 2 | -22.5% | -23.6% to -22.5% | 0 | 0 | -12.7% | 2 |
| class RICH, legacy tier WATCHLIST (2009-12-18 to 2009-12-31) | 3 | -32.4% | -33.3% to -31.6% | 0 | 0 | -25.2% | 3 |
| FY09E $0.32 (2009-01-02 to 2009-02-27) | 9 | +162.8% | +138.5% to +246.6% | 9 | 9 | +161.8% | 9 |
| FY10E $0.23 (2009-03-06 to 2009-12-31) | 44 | +10.0% | -33.3% to +100.1% | 13 | 3 | +25.5% | 18 |
| latest print Q3 FY09 (2009-01-02 to 2009-02-27) | 9 | +162.8% | +138.5% to +246.6% | 9 | 9 | +161.8% | 9 |
| latest print Q4 FY09 (2009-03-06 to 2009-05-22) | 12 | +56.5% | +30.8% to +100.1% | 11 | 3 | +73.2% | 11 |
| latest print Q1 FY10 (2009-05-29 to 2009-08-21) | 13 | +12.9% | -10.9% to +41.5% | 2 | 0 | +40.6% | 2 |
| latest print Q2 FY10 (2009-08-28 to 2009-11-27) | 14 | -4.1% | -17.9% to +2.6% | 0 | 0 | +6.3% | 0 |
| latest print Q3 FY10 (2009-12-04 to 2009-12-31) | 5 | -31.6% | -33.3% to -22.5% | 0 | 0 | -22.2% | 5 |

- **CHEAP held on 22 of 42 dates.** The 20 misses are 2009-05-22 ($10.96) and all 19 CHEAP dates from 2009-06-12 on ($11-16).
- **RICH held on 5 of 5** (December 2009, $18-21: -33.3% to -22.5%). The six FAIR dates returned -17.9% to -2.7%, all more than 15 points behind SPY.
- **The price ranked them again:** Spearman -0.97 and -1.00; the EPP gap and Ratio B the same, on one anchor. The adjusted gap ranks them at +0.89, since it falls as the price rises; the proxy composite (-0.13) says nothing.
- Over three years 14 of 53 cleared the hurdle and 9 beat SPY (-64.6% to +136.6%).

## Across 2008-2009

- **The call held on 79 of 105 dates and the hurdle was cleared on 59.** All 61 entries on the $0.32 anchor held; 18 of the 44 on $0.23 did.
- **Robustness separated the CHEAP calls:** 74 of the 75 dates on which all eight variants agree held, none of the 19 on which a variant differs. The split dates are also the later and dearer ones, so this is one episode, not a test.
- **BULL never came near.** To February 2009 no two-year price reached more than 0.08 times the BULL price, which grows EPS 190.9% a year from the only change in the history. After, 0.50 times.
- Prices landed nearest BEAR on 60 dates and BASE on 45.
- Hypotheses only, to test on other tickers and periods and never to fold into MRVL's method or fact sheet: (1) with a two-year history the class is a statement about price against one old anchor, and price alone ranks outcomes as well;
  (2) CHEAP with a variant that disagrees is weaker than CHEAP with all eight; (3) a growth rate from one year's rebound makes Ratio B, and with it the tier, a constant.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-02-19) | 2 | -18.3% | -26.4% to -18.3% | 0 | 0 | -26.1% | 2 |
| class RICH, legacy tier ACCUMULATE (2010-01-15 to 2010-02-26) | 5 | -17.4% | -24.5% to -8.4% | 0 | 0 | -22.5% | 5 |
| class FAIR, legacy tier BUY (2010-01-29 to 2010-01-29) | 1 | -9.4% | -9.4% to -9.4% | 0 | 0 | -13.9% | 0 |
| class CHEAP, legacy tier BUY (2010-03-05 to 2010-12-31) | 44 | -36.0% | -61.1% to -17.0% | 0 | 0 | -23.8% | 0 |
| FY10E $0.23 (2010-01-08 to 2010-02-26) | 8 | -17.4% | -26.4% to -8.4% | 0 | 0 | -22.5% | 7 |
| FY11E $0.54 (2010-03-05 to 2010-12-31) | 44 | -36.0% | -61.1% to -17.0% | 0 | 0 | -23.8% | 0 |
| latest print Q3 FY10 (2010-01-08 to 2010-02-26) | 8 | -17.4% | -26.4% to -8.4% | 0 | 0 | -22.5% | 7 |
| latest print Q4 FY10 (2010-03-05 to 2010-05-14) | 11 | -26.8% | -31.9% to -20.8% | 0 | 0 | -27.8% | 0 |
| latest print Q1 FY11 (2010-05-21 to 2010-08-13) | 13 | -33.4% | -37.2% to -17.0% | 0 | 0 | -14.9% | 0 |
| latest print Q2 FY11 (2010-08-20 to 2010-11-12) | 13 | -45.8% | -60.3% to -35.0% | 0 | 0 | -23.2% | 0 |
| latest print Q3 FY11 (2010-11-19 to 2010-12-31) | 7 | -56.7% | -61.1% to -54.9% | 0 | 0 | -36.0% | 0 |

- **RICH held on 7 of 7** (January and February, $17-21: -26.4% to -8.4%). The one FAIR date returned -9.4%, far behind SPY.
- **CHEAP held on none of its 44 dates.** The step from $0.23 to $0.54 on 2010-03-05 took the class from RICH to CHEAP at almost the same price ($19.32 to $20.40); the entries after it returned -61.1% to -17.0%, worse than the RICH ones before.
- **Earnings kept rising to $1.34 and the price still fell:** the multiple went from 34-41x to 11-12x in a year. The window's median (48-59x) was no guide to it.
- Nothing ranked the two-year return (price +0.03, EPP gap +0.13); price ranked the average of months 12-24 at -0.84. Over three years no date cleared the hurdle or beat SPY (-62.1% to -5.7%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | -20.1% | -60.0% to +12.9% | 0 | 0 | -31.5% | 0 |
| FY11E $0.54 (2011-01-07 to 2011-02-25) | 8 | -50.7% | -60.0% to -47.0% | 0 | 0 | -41.9% | 0 |
| FY12E $1.34 (2011-03-04 to 2011-12-30) | 44 | -17.9% | -36.4% to +12.9% | 0 | 0 | -30.8% | 0 |
| latest print Q3 FY11 (2011-01-07 to 2011-02-25) | 8 | -50.7% | -60.0% to -47.0% | 0 | 0 | -41.9% | 0 |
| latest print Q4 FY11 (2011-03-04 to 2011-05-20) | 12 | -31.1% | -36.4% to -17.9% | 0 | 0 | -32.4% | 0 |
| latest print Q1 FY12 (2011-05-27 to 2011-08-12) | 12 | -19.6% | -28.4% to +3.4% | 0 | 0 | -33.0% | 0 |
| latest print Q2 FY12 (2011-08-19 to 2011-11-11) | 13 | -12.6% | -25.8% to +6.1% | 0 | 0 | -26.0% | 0 |
| latest print Q3 FY12 (2011-11-18 to 2011-12-30) | 7 | +2.4% | -3.6% to +12.9% | 0 | 0 | -20.1% | 0 |

- **CHEAP held on none of 52 dates,** all on BUY and all with the eight variants in agreement, at percentiles of 0 to 46. Returns were -60.0% to +12.9%, 44 to 79 points behind SPY.
- **A P/E of 9-12x on record earnings was no floor:** $1.34 was followed by $0.99 and $0.54. The gap to the EPP floor stood at -53% to -39% from March on.
- Price ranked the outcomes (Spearman -0.93), the EPP gap likewise; the adjusted gap +0.40, the proxy composite -0.63. No date cleared the hurdle over three years.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +31.0% | -10.6% to +107.1% | 25 | 15 | +21.6% | 25 |
| FY12E $1.34 (2012-01-06 to 2012-02-17) | 7 | -3.8% | -10.6% to +5.9% | 0 | 0 | -24.8% | 0 |
| FY13E $0.99 (2012-02-24 to 2012-12-28) | 45 | +34.1% | +1.1% to +107.1% | 25 | 15 | +29.6% | 25 |
| latest print Q3 FY12 (2012-01-06 to 2012-02-17) | 7 | -3.8% | -10.6% to +5.9% | 0 | 0 | -24.8% | 0 |
| latest print Q4 FY12 (2012-02-24 to 2012-05-11) | 12 | +5.9% | +1.1% to +16.3% | 0 | 0 | -14.7% | 0 |
| latest print Q1 FY13 (2012-05-18 to 2012-08-10) | 13 | +30.0% | +10.7% to +39.9% | 6 | 0 | +21.6% | 6 |
| latest print Q2 FY13 (2012-08-17 to 2012-11-09) | 13 | +46.9% | +31.0% to +78.4% | 12 | 8 | +55.2% | 12 |
| latest print Q3 FY13 (2012-11-16 to 2012-12-28) | 7 | +78.7% | +74.7% to +107.1% | 7 | 7 | +76.2% | 7 |

- **CHEAP held on 25 of 52 dates,** all from 2012-06-01 on and at $7-12. The 15 that beat SPY are those from 2012-09-21 on.
- **The best entries came after the verdict:** the eight weekly closes from 2012-12-28 to 2013-02-15 ($7.17-9.51) returned +67.9% to +107.1%. The models carried the verdict as text and no figure; the class was CHEAP before and after it.
- Price ranked the outcomes again (-0.97; EPP gap -0.86; adjusted gap +0.27). The proxy composite was the same on every date. Over three years no date cleared the hurdle.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-27) | 50 | +23.1% | -35.1% to +92.1% | 22 | 20 | +26.7% | 22 |
| class FAIR, legacy tier BUY (2013-11-22 to 2013-12-31) | 3 | -35.7% | -37.0% to -35.2% | 0 | 0 | -9.8% | 0 |
| FY13E $0.99 (2013-01-04 to 2013-02-15) | 7 | +82.6% | +67.9% to +92.1% | 7 | 7 | +58.5% | 7 |
| FY14E $0.54 (2013-02-22 to 2013-12-31) | 46 | +6.6% | -37.0% to +69.6% | 15 | 13 | +19.3% | 15 |
| latest print Q3 FY13 (2013-01-04 to 2013-02-15) | 7 | +82.6% | +67.9% to +92.1% | 7 | 7 | +58.5% | 7 |
| latest print Q4 FY13 (2013-02-22 to 2013-05-17) | 13 | +50.9% | +29.2% to +69.6% | 12 | 12 | +38.2% | 12 |
| latest print Q1 FY14 (2013-05-24 to 2013-08-16) | 13 | +15.5% | -1.5% to +34.8% | 3 | 1 | +19.9% | 3 |
| latest print Q2 FY14 (2013-08-23 to 2013-11-15) | 13 | -16.3% | -35.1% to -2.6% | 0 | 0 | +15.7% | 0 |
| latest print Q3 FY14 (2013-11-22 to 2013-12-31) | 7 | -34.2% | -37.0% to -28.5% | 0 | 0 | -7.3% | 0 |

- **CHEAP held on 22 of 50 dates,** the last on 2013-06-21. Entries from late August on returned -35.1% to -2.6%; the three FAIR dates -37.0% to -35.2%, all missed.
- The step down from $0.99 to $0.54 on 2013-02-22 left the class at CHEAP, but the variants no longer agreed: from there on robustness is split on 45 of 46 dates.
- Price ranked the outcomes at -0.94, the EPP gap and Ratio B the same on one anchor; the adjusted gap +0.82. Over three years no date cleared the hurdle or beat SPY (-16.1% to +23.2%).

## Across 2010-2013

- **The call held on 54 of 209 dates:** CHEAP on 47 of 198, RICH on 7 of 7, FAIR on 0 of 4. 47 dates cleared the hurdle and 35 beat SPY; over three years none did either.
- **CHEAP held in one stretch only,** 2012-06-01 to 2013-06-21 (47 of 56 dates), every hit bought below $12. Outside it all 142 CHEAP dates missed.
- **Robustness did not help here:** CHEAP held on 33 of the 156 dates where all eight variants agree and on 14 of the 42 where they differ, the reverse of 2008-2009.
- **BULL never came near:** the best two-year outcome was worth about 0.54 times the BULL price in 2010 and 0.13 times in 2011 and 2012. Outcomes landed nearest BEAR on 147 dates and BASE on 62.
- **Price alone ranked the two-year return at -0.85 over the range;** the EPP gap (-0.22), Ratio B (-0.15) and the adjusted gap (-0.28) did not, since each jumps when a Q4 release changes the anchor year.
- Hypotheses only, to test on other tickers and periods and never to fold into MRVL's method or fact sheet: (1) a window whose multiples come from years of near-zero GAAP earnings calls every normal year CHEAP;
  (2) a class that changes on an earnings step at an unchanged price says more about the anchor than about the price; (3) a CHEAP call on peak earnings is weak where the trailing EPS is already falling.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-11-21) | 46 | -30.8% | -42.8% to +12.0% | 0 | 0 | -28.7% | 0 |
| class FAIR, legacy tier BUY (2014-11-28 to 2014-11-28) | 1 | +4.5% | +4.5% to +4.5% | 0 | 0 | -25.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2014-12-05 to 2014-12-26) | 4 | +3.2% | -3.5% to +3.5% | 0 | 0 | -22.9% | 4 |
| FY14E $0.54 (2014-01-10 to 2014-02-14) | 6 | -40.7% | -42.8% to -36.6% | 0 | 0 | -18.4% | 0 |
| FY15E $0.64 (2014-02-21 to 2014-03-21) | 5 | -32.9% | -38.2% to -32.4% | 0 | 0 | -28.7% | 0 |
| FY15E $0.63 (2014-03-28 to 2014-12-26) | 40 | -8.0% | -36.6% to +12.0% | 0 | 0 | -28.8% | 5 |
| latest print Q3 FY14 (2014-01-10 to 2014-02-14) | 6 | -40.7% | -42.8% to -36.6% | 0 | 0 | -18.4% | 0 |
| latest print Q4 FY14 (2014-02-21 to 2014-05-16) | 13 | -33.6% | -38.2% to -25.2% | 0 | 0 | -31.2% | 0 |
| latest print Q1 FY15 (2014-05-23 to 2014-08-15) | 13 | -28.4% | -34.5% to -7.9% | 0 | 0 | -31.7% | 0 |
| latest print Q2 FY15 (2014-08-22 to 2014-11-14) | 13 | -0.4% | -8.1% to +12.0% | 0 | 0 | -24.3% | 0 |
| latest print Q3 FY15 (2014-11-21 to 2014-12-26) | 6 | +3.5% | -3.5% to +8.9% | 0 | 0 | -23.4% | 5 |

- **CHEAP held on none of its 46 dates** ($12-16): -42.8% to +12.0% over two years, all behind SPY, with a drawdown of 51-53%. The eight variants agreed on none of them.
- **FAIR held on 5 of 5** (from 2014-11-28): the price came back to where it was, within 15 points of SPY.
- The step from $0.54 to $0.64 on 2014-02-21 changed nothing. The model stayed on BUY to November, on growth of +21% to +23% a year at 47-60x earnings in BULL.
- Price ranked the two-year return at -0.75, the EPP gap at -0.72; the adjusted gap (-0.21) said little. Over three years 9 of 51 cleared the hurdle and 17 beat SPY (-2.3% to +71.6%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2015-01-02 to 2015-03-20) | 10 | -0.3% | -7.4% to +6.0% | 0 | 0 | -25.0% | 3 |
| class RICH, legacy tier WATCHLIST (2015-02-06 to 2015-02-13) | 2 | +0.1% | -2.6% to +0.1% | 0 | 0 | -27.6% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2015-03-27 to 2015-06-19) | 4 | +6.0% | +1.9% to +22.4% | 0 | 1 | -14.4% | 1 |
| class CHEAP, legacy tier BUY (2015-04-02 to 2015-12-31) | 37 | +55.7% | +6.6% to +173.0% | 22 | 32 | +33.4% | 32 |
| FY15E $0.63 (2015-01-02 to 2015-02-13) | 7 | -2.6% | -7.4% to +0.1% | 0 | 0 | -26.7% | 3 |
| FY16E $0.84 (2015-02-20 to 2015-12-31) | 46 | +30.3% | -0.3% to +173.0% | 22 | 33 | +17.9% | 35 |
| latest print Q3 FY15 (2015-01-02 to 2015-02-13) | 7 | -2.6% | -7.4% to +0.1% | 0 | 0 | -26.7% | 3 |
| latest print Q4 FY15 (2015-02-20 to 2015-05-15) | 13 | +6.0% | -0.3% to +16.1% | 0 | 0 | -16.3% | 2 |
| latest print Q1 FY16 (2015-05-22 to 2015-09-04) | 16 | +29.7% | +22.4% to +68.9% | 5 | 16 | +14.7% | 16 |
| latest print Q2 FY16 (2015-09-11 to 2015-12-04) | 13 | +118.6% | +93.9% to +173.0% | 13 | 13 | +76.6% | 13 |
| latest print Q3 FY16 (2015-12-08 to 2015-12-31) | 4 | +163.5% | +148.7% to +167.5% | 4 | 4 | +97.2% | 4 |

- **CHEAP held on 33 of 41 dates.** The eight misses are the first eight, 2015-03-27 to 05-15 ($14-15); every CHEAP date from 2015-05-22 on beat SPY, and all 17 from 2015-09-11 on cleared the hurdle (+93.9% to +173.0%).
- **The best entries came with the worst news:** the preliminary loss of September, the investigation, no balance sheet. The price stood at 10-11x the last clean year, at percentiles of 0 to 2.
- FAIR held on 3 of 10 and RICH on 2 of 2, all from January to March at $15-17.
- Price ranked the outcomes at -0.96, the EPP gap at -0.97, the adjusted gap +0.86. Over three years 38 of 53 cleared the hurdle and all beat SPY.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-12-30) | 50 | +113.9% | +6.9% to +199.9% | 43 | 44 | +84.5% | 44 |
| class CHEAP, legacy tier ACCUMULATE (2016-11-18 to 2016-11-25) | 2 | +10.7% | +10.0% to +10.7% | 0 | 0 | +42.9% | 0 |
| FY16E $0.84 (2016-01-08 to 2016-07-15) | 28 | +127.1% | +99.5% to +199.9% | 28 | 28 | +100.5% | 28 |
| FY17E $0.84 (2016-07-21 to 2016-12-30) | 24 | +45.5% | +6.9% to +98.0% | 15 | 16 | +63.5% | 16 |
| latest print Q3 FY16 (2016-01-08 to 2016-07-15) | 28 | +127.1% | +99.5% to +199.9% | 28 | 28 | +100.5% | 28 |
| latest print Q4 FY16 (2016-07-21 to 2016-07-21) | 1 | +98.0% | +98.0% to +98.0% | 1 | 1 | +82.7% | 1 |
| latest print Q1 FY17 (2016-07-29 to 2016-09-02) | 6 | +87.6% | +62.6% to +91.5% | 6 | 6 | +76.4% | 6 |
| latest print Q2 FY17 (2016-09-07 to 2016-11-11) | 10 | +45.5% | +23.4% to +57.8% | 8 | 8 | +63.8% | 8 |
| latest print Q3 FY17 (2016-11-18 to 2016-12-30) | 7 | +10.5% | +6.9% to +17.9% | 0 | 1 | +43.8% | 1 |

- **CHEAP held on 44 of 52 dates,** 43 of them over the hurdle. The eight misses are late, 2016-10-28 to 12-23 but for one ($13-15): +6.9% to +30.0%, with SPY ahead.
- **The dates without reports did best:** the 28 from January to 2016-07-15, with Q3 FY16 as the latest print, returned +99.5% to +199.9%.
- Leaving FY2016 out kept $0.84 as the anchor. A model on the loss year's derived $0.06 would have said RICH from 2016-07-21 on, before +62.6% to +98.0% to early September.
- Price ranked the outcomes at -0.95, the proxy composite -0.86: the signals were worst when the entry was best. Over three years all 52 cleared the hurdle.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-08-18) | 15 | +62.4% | +17.9% to +78.4% | 13 | 15 | +29.5% | 15 |
| class CHEAP, legacy tier ACCUMULATE (2017-01-13 to 2017-03-24) | 6 | +27.0% | +16.9% to +27.9% | 0 | 5 | +21.6% | 5 |
| class FAIR, legacy tier ACCUMULATE (2017-02-03 to 2017-09-29) | 14 | +38.4% | +20.2% to +46.9% | 8 | 12 | +17.0% | 8 |
| class FAIR, legacy tier BUY (2017-06-30 to 2017-07-21) | 3 | +56.1% | +47.0% to +62.5% | 3 | 3 | +20.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-09-15 to 2017-11-03) | 6 | +36.8% | +31.2% to +43.6% | 5 | 6 | +15.8% | 0 |
| class RICH, legacy tier WATCHLIST (2017-11-10 to 2017-12-29) | 6 | +26.5% | +11.8% to +36.9% | 2 | 3 | +7.7% | 3 |
| class RICH, legacy tier AVOID (2017-11-24 to 2017-11-30) | 2 | +20.2% | +11.2% to +20.2% | 0 | 0 | +0.2% | 2 |
| FY17E $0.84 (2017-01-06 to 2017-02-24) | 8 | +23.0% | +17.9% to +26.2% | 0 | 6 | +31.7% | 8 |
| FY18E $0.84 (2017-03-03 to 2017-03-24) | 4 | +27.5% | +16.9% to +27.9% | 0 | 3 | +21.4% | 3 |
| FY18E $0.93 (2017-03-31 to 2017-12-29) | 40 | +41.7% | +11.2% to +78.4% | 31 | 35 | +16.6% | 22 |
| latest print Q3 FY17 (2017-01-06 to 2017-02-24) | 8 | +23.0% | +17.9% to +26.2% | 0 | 6 | +31.7% | 8 |
| latest print Q4 FY17 (2017-03-03 to 2017-05-19) | 12 | +44.3% | +16.9% to +70.0% | 8 | 11 | +26.5% | 11 |
| latest print Q1 FY18 (2017-05-26 to 2017-08-18) | 13 | +53.3% | +26.8% to +78.4% | 11 | 13 | +20.1% | 8 |
| latest print Q2 FY18 (2017-08-25 to 2017-11-24) | 14 | +37.0% | +11.2% to +46.9% | 12 | 13 | +15.8% | 2 |
| latest print Q3 FY18 (2017-11-30 to 2017-12-29) | 5 | +20.2% | +11.8% to +26.5% | 0 | 1 | +4.2% | 4 |

- **CHEAP held on 20 of 21 dates** (the miss is 2017-03-10), 13 of them over the hurdle: +16.9% to +78.4%.
- **RICH held on 5 of 14,** the dates from 2017-11-24 to 12-22 ($21-24: +11.2% to +21.2%). The eight to 11-17 and the one of 12-29 beat SPY. FAIR held on 8 of 17; its misses rose too far.
- Ratio B ranked the two-year return at -0.69 and the adjusted gap at +0.63, better than price (-0.31), which ranked the average of months 12-24 at -0.95. Every entry sat through the same low of late 2018 (-41% at most).
- Over three years 47 of 52 cleared the hurdle and all beat SPY.

## Across 2014-2017

- **The call held on 120 of 208 dates:** CHEAP on 97 of 160, FAIR on 16 of 32, RICH on 7 of 16. 96 dates cleared the hurdle and 121 beat SPY; over three years 146 and 174 did.
- **Robustness separated the CHEAP calls,** as in 2008-2009 and unlike 2010-2013: 55 of the 57 dates on which all eight variants agree held, 42 of the 103 on which they differ.
- **The old anchor did no harm here.** From 2016-07-21, with two years out and FY2015 standing in, 49 of 76 calls held. The company returned to that level of earnings later; a series in which it did not would show the other side.
- **BULL was reached for the first time:** entries of early 2016 were worth up to 1.06 times the BULL price after two years. Outcomes landed nearest BASE on 104 dates, BULL on 74 and BEAR on 30.
- Over the range price ranked the two-year return at -0.56 and the EPP gap at -0.64; Ratio B (-0.10), the adjusted gap (+0.12) and the proxy composite (-0.12) did not.
- Hypotheses only, to test on other tickers and periods and never to fold into MRVL's method or fact sheet: (1) a CHEAP call below the 10th percentile on the last clean year, with that year's earnings in doubt, did better than one at the median on fresh earnings;
  (2) all eight variants agreeing marks the stronger CHEAP calls when the price is also low in its own range; (3) leaving a settlement year out is what kept the class useful through a one-off loss.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-08-31) | 32 | +36.1% | -21.4% to +87.3% | 16 | 25 | +16.5% | 7 |
| class RICH, legacy tier WATCHLIST (2018-02-02 to 2018-02-16) | 3 | +12.9% | +9.3% to +15.0% | 0 | 0 | +6.9% | 3 |
| class FAIR, legacy tier ACCUMULATE (2018-09-07 to 2018-09-28) | 4 | +109.2% | +94.6% to +109.3% | 4 | 4 | +49.1% | 0 |
| class FAIR, legacy tier BUY (2018-10-05 to 2018-11-30) | 9 | +160.5% | +112.5% to +190.3% | 9 | 9 | +87.7% | 0 |
| class CHEAP, legacy tier BUY (2018-12-07 to 2018-12-28) | 4 | +203.3% | +189.0% to +220.6% | 4 | 4 | +112.1% | 4 |
| FY18E $0.93 (2018-01-05 to 2018-03-02) | 9 | +13.2% | -4.2% to +22.3% | 0 | 2 | +4.0% | 7 |
| FY19E $0.85 (2018-03-09 to 2018-12-28) | 43 | +71.4% | -21.4% to +220.6% | 33 | 40 | +25.8% | 7 |
| latest print Q3 FY18 (2018-01-05 to 2018-03-02) | 9 | +13.2% | -4.2% to +22.3% | 0 | 2 | +4.0% | 7 |
| latest print Q4 FY18 (2018-03-09 to 2018-05-25) | 12 | +23.2% | -21.4% to +37.1% | 2 | 9 | +15.9% | 3 |
| latest print Q1 FY19 (2018-06-01 to 2018-08-31) | 14 | +69.9% | +50.9% to +87.3% | 14 | 14 | +21.3% | 0 |
| latest print Q2 FY19 (2018-09-07 to 2018-11-30) | 13 | +138.3% | +94.6% to +190.3% | 13 | 13 | +68.1% | 0 |
| latest print Q3 FY19 (2018-12-07 to 2018-12-28) | 4 | +203.3% | +189.0% to +220.6% | 4 | 4 | +112.1% | 4 |

- **RICH held on 10 of 35 dates,** all by 2018-03-23 ($21-24). Later entries of the spring ran past SPY, those from June on past the hurdle: +50.9% to +87.3%.
- **CHEAP held on all four dates** (December 2018, $15-16: +189.0% to +220.6%), and every FAIR call missed on the upside (+94.6% to +190.3%).
- Price ranked the two-year return at -0.85, the EPP gap at -0.73, the P/E percentile at -0.71 and Ratio B at -0.62. The lower the price of an entry, the better it did; the class steps from RICH to FAIR to CHEAP point the same way.
- Every entry sat through a fall of 38% to 41% at some point. Over three years all 52 cleared the hurdle and beat SPY.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-01-04) | 1 | +188.1% | +188.1% to +188.1% | 1 | 1 | +106.4% | 1 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-02-01) | 4 | +195.7% | +189.8% to +203.6% | 4 | 4 | +96.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-02-08 to 2019-02-15) | 2 | +188.4% | +183.2% to +188.4% | 2 | 2 | +95.2% | 0 |
| class RICH, legacy tier AVOID (2019-02-22 to 2019-12-27) | 45 | +143.9% | +81.4% to +258.5% | 45 | 45 | +91.9% | 0 |
| FY19E $0.85 (2019-01-04 to 2019-03-01) | 9 | +188.4% | +149.6% to +203.6% | 9 | 9 | +93.2% | 1 |
| FY20E $0.85 (2019-03-08 to 2019-12-27) | 43 | +143.1% | +81.4% to +258.5% | 43 | 43 | +94.0% | 0 |
| latest print Q3 FY19 (2019-01-04 to 2019-03-01) | 9 | +188.4% | +149.6% to +203.6% | 9 | 9 | +93.2% | 1 |
| latest print Q4 FY19 (2019-03-08 to 2019-05-24) | 12 | +117.0% | +81.4% to +144.3% | 12 | 12 | +86.9% | 0 |
| latest print Q1 FY20 (2019-05-31 to 2019-08-23) | 13 | +130.7% | +102.7% to +162.7% | 13 | 13 | +83.5% | 0 |
| latest print Q2 FY20 (2019-08-30 to 2019-11-29) | 14 | +171.4% | +137.6% to +186.3% | 14 | 14 | +106.4% | 0 |
| latest print Q3 FY20 (2019-12-05 to 2019-12-27) | 4 | +241.8% | +226.1% to +258.5% | 4 | 4 | +119.5% | 0 |

- **RICH missed on all 45 dates:** each cleared the hurdle and beat SPY (+81.4% to +258.5%). FAIR missed on six, CHEAP held on its one.
- The anchor is the reason for the class: at $0.85 the P/E sat at the 81st to 98th percentile of its range, while the price followed revenue and margins that GAAP earnings did not show.
- Price hardly ranked the returns within the year (-0.08); Ratio B was infinite on 41 of 52 dates.
- Over three years 49 of 52 cleared the hurdle and all beat SPY.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +58.8% | -21.2% to +284.6% | 33 | 36 | +93.7% | 17 |
| FY20E $0.85 (2020-01-03 to 2020-02-28) | 9 | +193.0% | +165.7% to +236.9% | 9 | 9 | +143.5% | 0 |
| FY21E $0.85 (2020-03-06 to 2020-12-31) | 44 | +36.9% | -21.2% to +284.6% | 24 | 27 | +80.5% | 17 |
| latest print Q3 FY20 (2020-01-03 to 2020-02-28) | 9 | +193.0% | +165.7% to +236.9% | 9 | 9 | +143.5% | 0 |
| latest print Q4 FY20 (2020-03-06 to 2020-05-22) | 12 | +162.1% | +81.0% to +284.6% | 12 | 12 | +158.3% | 0 |
| latest print Q1 FY21 (2020-05-29 to 2020-08-21) | 13 | +54.0% | +22.9% to +87.9% | 11 | 11 | +88.0% | 2 |
| latest print Q2 FY21 (2020-08-28 to 2020-11-27) | 14 | +9.1% | -12.7% to +32.4% | 1 | 4 | +59.0% | 10 |
| latest print Q3 FY21 (2020-12-04 to 2020-12-31) | 5 | -16.9% | -21.2% to +4.2% | 0 | 0 | +18.9% | 5 |

- **RICH held on 17 of 53 dates,** two in July and all from 2020-09-25 ($37 and more). Entries to May returned +81.0% to +284.6%.
- **Price ranked the two-year return at -0.96** and so did the EPP gap, with the class the same on every date: the distance from the floor said more than the label. Ratio B was infinite throughout.
- Over three years 31 cleared the hurdle and 39 beat SPY.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -11.8% | -40.1% to +36.6% | 1 | 9 | -20.1% | 43 |
| FY21E $0.85 (2021-01-08 to 2021-02-26) | 8 | -14.0% | -25.5% to -6.0% | 0 | 0 | +2.4% | 8 |
| FY22E $0.85 (2021-03-05 to 2021-12-31) | 44 | -11.5% | -40.1% to +36.6% | 1 | 9 | -21.8% | 35 |
| latest print Q3 FY21 (2021-01-08 to 2021-02-26) | 8 | -14.0% | -25.5% to -6.0% | 0 | 0 | +2.4% | 8 |
| latest print Q4 FY21 (2021-03-05 to 2021-06-04) | 14 | -11.5% | -19.9% to +36.6% | 1 | 2 | -0.5% | 12 |
| latest print Q1 FY22 (2021-06-09 to 2021-08-20) | 11 | +4.9% | -4.7% to +20.1% | 0 | 7 | -21.1% | 4 |
| latest print Q2 FY22 (2021-08-27 to 2021-11-26) | 14 | -17.0% | -30.3% to -5.0% | 0 | 0 | -26.0% | 14 |
| latest print Q3 FY22 (2021-12-03 to 2021-12-31) | 5 | -30.7% | -40.1% to -28.5% | 0 | 0 | -41.7% | 5 |

- **RICH held on 43 of 52 dates:** a median of -11.8%, one date over the hurdle (+36.6%). The nine misses, from 2021-05-28 to 08-06, beat SPY by 0.5 to 33.7 points.
- All 19 entries from 2021-08-27 lost money over two years (-5.0% to -40.1%); the worst fall within two years was 62%.
- Over three years only five cleared the hurdle and 21 beat SPY.

## Across 2018-2021

- **The call held on 75 of 209 dates:** CHEAP on 5 of 5, FAIR on none of 19, RICH on 70 of 185. 119 dates cleared the hurdle and 139 beat SPY; over three years 137 and 164 did. The same RICH call on every date of the range would have held on 70 as well.
- **The anchor lost its use.** From March 2018 one year of GAAP earnings stands for the company through three acquisitions and three years out. RICH was then true of every date from February 2019 to December 2021, through a rise from $19 to $89, and so carried no information: it missed for a year and a half and
  held for a year and a quarter.
- **Unanimity marked nothing here:** all eight variants agree on 182 dates, all RICH, of which 69 held. In 2008-2009 and 2014-2017 it marked the stronger calls.
- **What still ranked the returns was the price itself** (-0.70) and the EPP gap (-0.71), which move together while the anchor is fixed. Ratio B (-0.24), the adjusted gap (+0.13) and the proxy composite (-0.34) did less; Ratio B was infinite on 146 dates.
- Outcomes landed nearest XBULL on 127 dates, BULL on 75 and BASE on 7: with an old anchor the scenarios sit far below the price.
- Hypotheses only, to test on other tickers and periods and never to fold into MRVL's method or fact sheet: (1) a RICH call on an anchor more than two years old says little; (2) when the class does not change for years, the EPP gap ranks entries better than the label; (3) for a company whose GAAP results are
  dominated by acquisition amortization, the years a rule leaves out are the ones that matter.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +34.6% | -27.3% to +221.3% | 27 | 23 | +19.6% | 24 |
| FY22E $0.85 (2022-01-07 to 2022-02-25) | 8 | -1.0% | -27.3% to +3.3% | 0 | 0 | -20.9% | 8 |
| FY23E $0.85 (2022-03-04 to 2022-12-30) | 44 | +41.5% | -10.4% to +221.3% | 27 | 23 | +30.0% | 16 |
| latest print Q3 FY22 (2022-01-07 to 2022-02-25) | 8 | -1.0% | -27.3% to +3.3% | 0 | 0 | -20.9% | 8 |
| latest print Q4 FY22 (2022-03-04 to 2022-05-20) | 12 | +15.9% | -10.4% to +38.6% | 1 | 1 | -3.7% | 10 |
| latest print Q1 FY23 (2022-05-27 to 2022-08-19) | 13 | +33.6% | +2.1% to +68.0% | 7 | 4 | +19.6% | 6 |
| latest print Q2 FY23 (2022-08-26 to 2022-11-25) | 14 | +102.7% | +38.1% to +117.8% | 14 | 13 | +58.2% | 0 |
| latest print Q3 FY23 (2022-12-02 to 2022-12-30) | 5 | +202.8% | +117.7% to +221.3% | 5 | 5 | +87.8% | 0 |

- **RICH held on 24 of 52 dates:** all eight of January and February ($66-83, -27.3% to +3.3%), most of March to mid-June, and the last on 2022-08-12. From 2022-08-19 ($37-53) every entry cleared the hurdle or beat SPY, up to +221.3% at the end of December.
- The class was the same on every date, so what ranked the entries was the price: -0.96 with the two-year return, and the EPP gap the same. Ratio B was infinite throughout.
- Every entry fell by 34% to 60% within two years. Over three years 24 cleared the hurdle and 23 beat SPY.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +49.9% | -6.6% to +230.8% | 35 | 27 | +55.2% | 16 |
| FY23E $0.85 (2023-01-06 to 2023-02-24) | 8 | +154.3% | +124.4% to +230.8% | 8 | 8 | +86.5% | 0 |
| FY24E $0.85 (2023-03-03 to 2023-12-29) | 44 | +42.2% | -6.6% to +96.0% | 27 | 19 | +50.2% | 16 |
| latest print Q3 FY23 (2023-01-06 to 2023-02-24) | 8 | +154.3% | +124.4% to +230.8% | 8 | 8 | +86.5% | 0 |
| latest print Q4 FY23 (2023-03-03 to 2023-05-19) | 12 | +52.5% | +27.0% to +96.0% | 9 | 9 | +102.0% | 2 |
| latest print Q1 FY24 (2023-05-26 to 2023-08-18) | 13 | +17.7% | -6.6% to +36.2% | 2 | 0 | +33.2% | 11 |
| latest print Q2 FY24 (2023-08-25 to 2023-11-24) | 14 | +53.1% | +9.3% to +88.7% | 11 | 8 | +50.7% | 3 |
| latest print Q3 FY24 (2023-12-01 to 2023-12-29) | 5 | +43.0% | +41.5% to +74.9% | 5 | 2 | +36.3% | 0 |

- **RICH held on 16 of 52 dates,** eleven of them from 2023-05-26 to 08-04 ($58-66), after the jump that followed the first-quarter release. The eight entries of January and February returned +124.4% to +230.8%.
- The EPP gap ranked the two-year return at -0.79, the P/E percentile at -0.76 and price at -0.67. BASE lay between -5.6% and -18.0% a year from March on, while the shares rose.
- Of the 51 dates with a three-year horizon all cleared the hurdle and 50 beat SPY.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +141.5% | +5.9% to +332.7% | 40 | 41 | +46.5% | 10 |
| FY24E $0.85 (2024-01-05 to 2024-03-01) | 9 | +19.3% | +5.9% to +51.3% | 1 | 1 | +14.5% | 8 |
| FY25E $0.85 (2024-03-08 to 2024-12-20) | 42 | +184.4% | +19.4% to +332.7% | 39 | 40 | +57.6% | 2 |
| latest print Q3 FY24 (2024-01-05 to 2024-03-01) | 9 | +19.3% | +5.9% to +51.3% | 1 | 1 | +14.5% | 8 |
| latest print Q4 FY24 (2024-03-08 to 2024-05-24) | 12 | +125.6% | +19.4% to +156.7% | 10 | 10 | +18.3% | 2 |
| latest print Q1 FY25 (2024-05-31 to 2024-08-23) | 13 | +230.6% | +184.4% to +332.7% | 13 | 13 | +57.6% | 0 |
| latest print Q2 FY25 (2024-08-30 to 2024-11-29) | 14 | +185.9% | +32.7% to +272.6% | 14 | 14 | +94.9% | 0 |
| latest print Q3 FY25 (2024-12-05 to 2024-12-20) | 3 | +34.4% | +23.7% to +57.0% | 2 | 3 | +49.8% | 0 |

- **RICH held on 10 of 51 dates** (2024-01-12 to 03-15, $66-78). From 2024-03-22 all 40 entries cleared the hurdle or beat SPY, up to +332.7%. The closing date of the two-year window falls into 2026, a year in which the price ran from about $88 in March to $316 in June.
- Price ranked nothing within the year (-0.03) and the EPP gap pointed the wrong way (+0.20); the P/E percentile (-0.65) and the proxy composite (+0.67) did better.
- BULL's EPS lay below BEAR's on 39 of these dates. Every entry fell by about 61% within two years, to the low of April 2025.

## 2025 and 2026 (103 dates, no two-year result yet)

- **One year on (52 dates, 2024-12-27 to 2025-12-19):** a median of +159.3%, from -35.3% to +322.8%; 42 beat SPY. All 52 were RICH. The ten that trailed SPY are the early ones, before the fall of spring 2025.
- **The tiers of 2025 looked better than the class:** 11 ACCUMULATE dates returned a median of +224.6% over one year, 6 WATCHLIST dates +248.5% and 35 AVOID dates +76.6%. They sit in June to November 2025 at $63-77, so this is one stretch, not a pattern.
- 26 dates to 2026-06-18 have six months alone (median +149.7%, -46.7% to +216.0%). The 26 from 2026-06-26 on, the seven BUY dates of November and December 2026 among them, have no result.

## Across 2022-2026

- **The call held on 50 of 155 scored dates,** all RICH. 102 cleared the hurdle and 91 beat SPY; over three years 75 and 73 of 103 did.
- **All 259 dates are RICH, so the class carried no information.** The anchor was $0.85, earned in the year to February 2018, while the four latest quarters reached $1.58 by the last print. All eight variants agreed on every scored date.
- **What ranked the entries was where the price stood in its own range:** the P/E percentile at -0.50 with the two-year return, the EPP gap at -0.29, price at -0.14. The adjusted gap (+0.20) and the proxy composite (+0.31) had the right sign, weakly.
- Hypotheses only, to test on other tickers and periods and never to fold into MRVL's method or fact sheet: (4) while the class never changes, the P/E percentile still ranks the entries; (5) a P/E window that holds one old year and the current one
  measures the current year against itself, so its upper scenarios follow the price, and a BUY tier there says little.

## Across 2008-2026

**The two-year call held on 378 of 886 scored dates (43%),** about what the same label on every date would have scored: CHEAP on every date would have held on 55%, RICH on 45%. 423 cleared the hurdle and 450 beat SPY. Over three years (834 dates) the median was +47.0% and 456 beat SPY. 104 dates
from 2024-12-27 on have no two-year result.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 457 | 223 (49%) | 55% | +16.8% | -9.3 | 44% |
| FAIR | 61 | 16 (26%) | 26% | +29.5% | +12.6 | 56% |
| RICH | 368 | 139 (38%) | 45% | +37.7% | +10.9 | 58% |
| All | 886 | 378 (43%) |  | +29.2% | +0.7 | 51% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 5.11-17.68 | 52/0/0 | +70.8% | +84.2 | 37 | 52 of 52 |
| 2009 | 6.31-20.75 | 42/6/5 | +16.8% | -22.1 | 22 | 27 of 53 |
| 2010 | 14.51-22.18 | 44/1/7 | -33.9% | -61.2 | 0 | 7 of 52 |
| 2011 | 12.58-21.87 | 52/0/0 | -20.2% | -54.5 | 0 | 0 of 52 |
| 2012 | 7.17-16.64 | 52/0/0 | +30.5% | -19.9 | 25 | 25 of 52 |
| 2013 | 7.81-14.58 | 50/3/0 | +15.5% | -16.3 | 22 | 22 of 53 |
| 2014 | 12.15-16.19 | 46/5/0 | -25.8% | -38.8 | 0 | 5 of 51 |
| 2015 | 8.21-16.59 | 41/10/2 | +29.2% | +7.6 | 22 | 38 of 53 |
| 2016 | 8.11-14.80 | 52/0/0 | +107.6% | +74.7 | 43 | 44 of 52 |
| 2017 | 14.11-23.80 | 21/17/14 | +36.8% | +14.3 | 31 | 33 of 52 |
| 2018 | 14.89-24.34 | 4/13/35 | +65.8% | +47.8 | 33 | 14 of 52 |
| 2019 | 16.24-27.33 | 1/6/45 | +147.1% | +97.9 | 52 | 1 of 52 |
| 2020 | 18.67-47.54 | 0/0/53 | +58.8% | +26.9 | 33 | 17 of 53 |
| 2021 | 41.51-89.02 | 0/0/52 | -11.9% | -15.8 | 1 | 43 of 52 |
| 2022 | 37.01-83.11 | 0/0/52 | +34.1% | -2.3 | 27 | 24 of 52 |
| 2023 | 36.10-65.51 | 0/0/52 | +47.6% | +0.2 | 35 | 16 of 52 |
| 2024 | 59.25-120.77 | 0/0/51 | +141.5% | +97.7 | 40 | 10 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 468 | +16.6% | -9.2 | 44% |
| tier ACCUMULATE | 61 | +22.4% | +2.1 | 52% |
| tier WATCHLIST | 18 | +12.4% | -13.1 | 28% |
| tier AVOID | 339 | +49.9% | +13.5 | 61% |
| price below the EPP floor | 259 | +33.2% | -4.7 | 48% |
| price above the EPP floor | 627 | +27.9% | +1.0 | 52% |
| CHEAP on the highest EPS of the history | 164 | -9.6% | -48.6 | 37% |
| CHEAP on a lower EPS | 293 | +30.6% | -2.6 | 48% |
| label holds in every robustness variant | 649 | +37.3% | +7.0 | 55% |
| label changes in some variant | 237 | +11.8% | -9.5 | 41% |

- **No label beat its own base rate:** CHEAP held on 49% of its dates against 55%, FAIR on 26% against 26%, RICH on 38% against 45%. RICH dates returned more over two years (+37.7%) than CHEAP ones (+16.8%).
- **Within a year the price ranked the entries, across the years it did not.** The entry price and the P/E percentile had the right sign in 16 of 17 years, the EPP gap in 15, but over all 886 dates they stand at -0.07, +0.04 and +0.08: the level of the anchor changed less than the company did.
- **CHEAP failed in 2010, 2011 and 2014** (no entry of those years beat SPY) and worked in 2008 and 2016. On the highest EPS of the history it held on 37% of its dates, on a lower one on 55%.
- **RICH failed in 2018-2020 and 2022-2024** (77 of 288 dates held), when GAAP earnings showed acquisition costs, and worked in 2021 (43 of 52).
- **The usable year aged:** the EPS in use was up to three years old in 2008-2009 and in 2016-2018, and almost nine at the end. Of the eleven years from FY2016 to FY2026 seven are losses, three are distorted and one, FY2018, is usable.
- The kind is DURABLE on all 990 dates; today's profile says CYCLICAL. That changes the label only.
- Hypotheses only, never to fold into the method: the panic floor helped in 2008, 2015 and 2016 (91 of 91 dates below it beat SPY) and not in 2010-2012 (15 of 138), so it was a floor in a slump and no floor at a peak of earnings.
