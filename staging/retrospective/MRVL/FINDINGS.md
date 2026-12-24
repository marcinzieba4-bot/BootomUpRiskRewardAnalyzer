# MRVL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 MRVL weekly dates from 2008-01-04 to 2013-12-31 (Marvell Technology Group Ltd., Nasdaq: MRVL). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
Each batch was scored only after its point-in-time build, controls and sensitivities (ffac8bb870; 44767f797a for 2010-2013) and its README section with the firewall result (18c6c98393; c562551746) were committed and pushed; the outcomes were computed on 2026-12-24. Every
date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss both, FAIR should land within 15 points of SPY.
Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/mrvl/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`).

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
