# AMAT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 AMAT weekly dates from 2008-01-04 to 2009-12-31 (Applied Materials, Inc., Nasdaq: AMAT). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The batch was scored only after its point-in-time build with controls and sensitivities (d65c33aab1) and its README section with the firewall result (6721b6174f) were committed and pushed; the outcomes were computed on 2026-12-25.
Every date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even
count take the upper middle value. The tables come from `python3 retro/generators/amat/findings_tables.py 2008,2009`.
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

## Across 2008-2009

- **One class for two years, and mostly wrong.** CHEAP and BUY on all 105 dates; the call held on 28, the hurdle was cleared on 26, SPY beaten on 7. Two-year returns ran from -39.3% to +98.3%, and the entry price alone ranks them at -0.95.
- **BULL never came near.** The BULL price rests on a 75th-percentile multiple near 50x. No two-year price reached more than 0.44 times it; prices landed nearest BASE on 65 dates and BEAR on 40.
- **The robustness flag was right this time.** On the 28 dates on which a variant read RICH (2009-04-17, 05-01 and 05-14 to 11-06) three cleared the hurdle and none beat SPY. On the 77 on which all eight agreed, 23 cleared it.
- **The history's length is what the class turned on** (45 classes move if GAAP drops the years to FY2003, 76-77 on a short P/E window). These readings were not scored, and the choice must not be revisited because of this page.
- Hypotheses only, to test on other tickers and periods and never to fold into AMAT's method or fact sheet: (1) a ten-year P/E window that spans a bubble and a trough in earnings makes a cyclical stock CHEAP at almost any price;
  (2) for a cyclical supplier, a low multiple of peak earnings is weak evidence before the downturn's first loss quarters; (3) once anchor and window stand still, only price-driven measures rank the outcomes.
