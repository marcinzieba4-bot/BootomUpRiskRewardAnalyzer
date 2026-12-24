# MRVL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 MRVL weekly dates from 2008-01-04 to 2009-12-31 (Marvell Technology Group Ltd., Nasdaq: MRVL). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The batch was scored only after its point-in-time build, controls and sensitivities (ffac8bb870) and its README section with the firewall result (18c6c98393) were committed and pushed; the outcomes were computed on 2026-12-24. Every
date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss both, FAIR should land within 15 points of SPY.
Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/mrvl/findings_tables.py 2008,2009`.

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
