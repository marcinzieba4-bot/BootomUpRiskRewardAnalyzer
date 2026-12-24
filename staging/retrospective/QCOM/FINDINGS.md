# QCOM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 QCOM weekly dates from 2008-01-04 to 2009-12-31 (QUALCOMM Incorporated, Nasdaq: QCOM). They are **labels and hypotheses**: never feed
them back into the method or the fact sheet. The batch was scored on 2026-12-24, after its point-in-time build, validation and controls (a04db8f1cb) and its README section with the
sensitivities and the firewall result (20239f2b73) were committed and pushed. Every date has its 6-month, 1-, 2- and 3-year horizons. Returns include dividends. The 15%/yr hurdle is
+32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even count take the upper
middle value. The tables come from `python3 retro/generators/qcom/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -2.7% | -30.3% to +63.5% | 9 | 27 | +2.2% | 30 |
| FY08E $1.71 (2008-01-04 to 2008-01-18) | 3 | +30.2% | +29.9% to +30.9% | 0 | 3 | +11.2% | 3 |
| FY08E $1.7 (2008-01-25 to 2008-04-18) | 13 | +2.7% | -10.4% to +20.5% | 0 | 13 | +3.7% | 13 |
| FY08E $1.735 (2008-04-25 to 2008-10-31) | 28 | -17.7% | -30.3% to +30.2% | 0 | 5 | -9.3% | 5 |
| FY09E $1.66 (2008-11-07 to 2008-12-31) | 9 | +47.7% | +39.4% to +63.5% | 9 | 6 | +21.2% | 9 |
| latest print Q4 FY07 (2008-01-04 to 2008-01-18) | 3 | +30.2% | +29.9% to +30.9% | 0 | 3 | +11.2% | 3 |
| latest print Q1 FY08 (2008-01-25 to 2008-04-18) | 13 | +2.7% | -10.4% to +20.5% | 0 | 13 | +3.7% | 13 |
| latest print Q2 FY08 (2008-04-25 to 2008-07-18) | 13 | -22.1% | -27.0% to -8.5% | 0 | 3 | -7.5% | 3 |
| latest print Q3 FY08 (2008-07-25 to 2008-10-31) | 15 | -12.4% | -30.3% to +30.2% | 0 | 2 | -15.2% | 2 |
| latest print Q4 FY08 (2008-11-07 to 2008-12-31) | 9 | +47.7% | +39.4% to +63.5% | 9 | 6 | +21.2% | 9 |

- **CHEAP held on 30 of 53 dates, a little over half.** The class did not change all year, but the price ran from $30.17 to $56.37, and the result followed the price: all 19 dates to 2008-05-09 held,
  none of the 19 from 2008-05-16 to 2008-09-19, 2 of the 6 to 2008-10-31, and all 9 from 2008-11-07.
- **The failures cluster around the Nokia settlement.** The 15 entries on the July 2008 print, at up to 32.5x the April guide's $1.735, have a median of -12.4%; the ten entries from
  2008-06-13 to 2008-08-15 at $45-56 lost 17-30%. The model still said CHEAP and BUY, because the BULL price of about $119 rests on growth from FY2002's $0.32.
- **The crash entries cleared the hurdle.** All 9 dates from 2008-11-07 returned +39.4% to +63.5%, but only 6 beat SPY, which recovered as fast.
- **The price ranked the outcomes:** Spearman -0.96 on the two-year return; the EPP gap -0.96, Ratio B -0.93 and the adjusted gap +0.92 follow it. All 10 dates with an
  adjusted gap below 0.40 failed (13 others did too): within the year the graded output knew more than the class.
- Over three years 47 of 53 dates beat SPY and 10 cleared the hurdle (-12.4% to +87.9%).

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-10-30) | 43 | +33.2% | +1.5% to +80.9% | 25 | 10 | +13.2% | 30 |
| class FAIR, legacy tier ACCUMULATE (2009-11-06 to 2009-12-31) | 9 | +23.8% | +18.8% to +32.2% | 1 | 9 | +19.0% | 9 |
| FY09E $1.66 (2009-01-09 to 2009-01-23) | 3 | +48.4% | +44.0% to +51.8% | 3 | 1 | +15.2% | 3 |
| FY09E $1.9 (2009-01-30 to 2009-10-30) | 40 | +32.9% | +1.5% to +80.9% | 22 | 9 | +13.2% | 27 |
| FY10E $1.66 (2009-11-06 to 2009-12-31) | 9 | +23.8% | +18.8% to +32.2% | 1 | 9 | +19.0% | 9 |
| latest print Q4 FY08 (2009-01-09 to 2009-01-23) | 3 | +48.4% | +44.0% to +51.8% | 3 | 1 | +15.2% | 3 |
| latest print Q1 FY09 (2009-01-30 to 2009-04-24) | 13 | +49.8% | +32.2% to +80.9% | 13 | 2 | +18.8% | 13 |
| latest print Q2 FY09 (2009-04-28 to 2009-07-17) | 12 | +35.0% | +17.8% to +43.8% | 7 | 0 | +8.2% | 7 |
| latest print Q3 FY09 (2009-07-24 to 2009-10-30) | 15 | +21.0% | +1.5% to +34.7% | 2 | 7 | +13.2% | 7 |
| latest print Q4 FY09 (2009-11-06 to 2009-12-31) | 9 | +23.8% | +18.8% to +32.2% | 1 | 9 | +19.0% | 9 |

- **CHEAP held on 30 of 43 dates, by the hurdle rather than the market.** 25 cleared the hurdle and only 10 beat SPY: a market rebounding from March 2009 beat the stock on nearly every spring and
  summer entry. The 13 misses are 2009-06-05 to 06-26, 2009-07-17 and 2009-07-24 to 09-11 ($45-47).
- **All 9 FAIR dates held, and they did better against the market than the CHEAP ones.** They returned +18.8% to +32.2% and beat SPY every time; the CHEAP dates' median was +33.2%, but 33 of 43 trailed
  SPY. The change of class on 2009-11-06 came from FY2009's halved EPS, not from the price.
- **The best entries came with the worst news:** the 13 dates on the December 2008 quarter (guided revenue down 6-14%, EPS guidance suspended) all cleared the hurdle, with a median of +49.8%.
- Over three years 20 of 52 cleared the hurdle and 26 beat SPY (+19.9% to +95.6%).

## Across 2008-2009

- **The class added nothing here.** A CHEAP label on every date would have been right on the same 69 of 105 dates as the labels were. What separated good entries from bad was the entry price
  (-0.77 on the two-year return) and the EPP gap (-0.80); Ratio B (-0.57) and the adjusted gap (+0.45) were weaker. The 15 dates below the EPP floor returned a median of +55.9% and 14 of them held.
- **BULL never came near:** no two-year price reached more than 0.70 times it, and prices landed nearest BEAR on 59 dates and BASE on 46.
- **Agreement of the eight variants was no evidence.** They agreed on 90 dates, of which 60 held; on the other 15, 9 held.
- **The large judgement calls touch only the last nine dates.** Reading FY2009 as distorted, deriving a margin or using pro forma EPS would have made them CHEAP; all nine would have held then too (each beat SPY).
- Hypotheses only, to test on other tickers and periods and never to fold into QCOM's method or fact sheet: (1) a history that starts in a trough year turns Ratio B and the tier into a constant, so only the
  distance to the floor grades the dates; (2) CHEAP at a multiple above the window's median (2008-07-25 to 2008-08-29) is weak evidence; (3) a class that turns on one reported year's EPS says little about the next two.
