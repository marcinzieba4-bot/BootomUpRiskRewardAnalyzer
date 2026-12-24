# QCOM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 QCOM weekly dates from 2008-01-04 to 2009-12-31 (QUALCOMM Incorporated, Nasdaq: QCOM). They are **labels and hypotheses**: never feed
them back into the method or the fact sheet. The batch was scored on 2026-12-24, after its point-in-time build, validation and controls (a04db8f1cb) and its README section with the
sensitivities and the firewall result (20239f2b73) were committed and pushed. Every date has its 6-month, 1-, 2- and 3-year horizons. Returns include dividends. The 15%/yr hurdle is
+32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even count take the upper
middle value. The tables come from `python3 retro/generators/qcom/findings_tables.py 2008,2009`.

The 209 dates from 2010-01-08 to 2013-12-31 were added and scored on 2026-12-24 in the same way, after their build and validation, and their README part, sensitivities and firewall result (1d9a476ce1),
were committed and pushed (tables: `findings_tables.py 2010,2011,2012,2013`). The sections on 2008 and 2009 are unchanged.

The 208 dates from 2014-01-10 to 2017-12-29 were added and scored on 2026-12-24 in the same way, after their build and validation, and their README part, sensitivities and firewall result (614c0c525a),
were committed and pushed (tables: `findings_tables.py 2014,2015,2016,2017`). The earlier sections are unchanged.

The 209 dates from 2018-01-05 to 2021-12-31 were added and scored on 2026-12-24 in the same way, after their build and validation, and their README part, sensitivities and firewall result (3083664f65),
were committed and pushed (tables: `findings_tables.py 2018,2019,2020,2021`). The earlier sections are unchanged.

The 259 dates from 2022-01-07 to 2026-12-18 were added and scored on 2026-12-24 in the same way, after their build and validation, and their README part, sensitivities and firewall result (093a4bf84d),
were committed and pushed (tables: `findings_tables.py 2022,2023,2024,2025,2026`). Closes run to 2026-12-23 (the unfinished day of 2026-12-24 was left out), so 155 of the dates have a two-year result, the last on
2024-12-20. This is the last range; the section across all years closes the file. The earlier sections are unchanged.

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

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-01-15) | 2 | +19.8% | +16.7% to +19.8% | 0 | 2 | +11.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-01-22 to 2010-01-22) | 1 | +26.8% | +26.8% to +26.8% | 0 | 1 | +16.1% | 1 |
| class CHEAP, legacy tier BUY (2010-01-29 to 2010-12-31) | 37 | +63.0% | +26.2% to +77.2% | 33 | 37 | +46.5% | 37 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-19 to 2010-10-29) | 12 | +58.8% | +34.6% to +70.7% | 12 | 12 | +32.9% | 12 |
| FY10E $1.66 (2010-01-08 to 2010-04-16) | 15 | +63.0% | +16.7% to +76.8% | 12 | 15 | +38.1% | 13 |
| FY10E $1.765 (2010-04-23 to 2010-07-16) | 13 | +65.2% | +55.8% to +77.2% | 13 | 13 | +59.9% | 13 |
| FY10E $1.84 (2010-07-23 to 2010-10-29) | 15 | +55.9% | +34.6% to +68.1% | 15 | 15 | +44.1% | 15 |
| FY11E $2.15 (2010-11-05 to 2010-12-31) | 9 | +32.8% | +26.2% to +34.3% | 5 | 9 | +23.6% | 9 |
| latest print Q4 FY09 (2010-01-08 to 2010-01-22) | 3 | +19.8% | +16.7% to +26.8% | 0 | 3 | +11.8% | 1 |
| latest print Q1 FY10 (2010-01-29 to 2010-04-16) | 12 | +64.7% | +51.5% to +76.8% | 12 | 12 | +38.9% | 12 |
| latest print Q2 FY10 (2010-04-23 to 2010-07-16) | 13 | +65.2% | +55.8% to +77.2% | 13 | 13 | +59.9% | 13 |
| latest print Q3 FY10 (2010-07-23 to 2010-10-29) | 15 | +55.9% | +34.6% to +68.1% | 15 | 15 | +44.1% | 15 |
| latest print Q4 FY10 (2010-11-05 to 2010-12-31) | 9 | +32.8% | +26.2% to +34.3% | 5 | 9 | +23.6% | 9 |

- **49 of 49 CHEAP dates held,** 45 by the hurdle too, and all 52 dates of the year beat SPY (by 1.0 to 48.8pp). Entries at $32-38 from May to August sat below the EPP floor: 12 dates, median +65.2%.
- **The two RICH calls failed and the FAIR one held.** January 2010, at 28-30x, returned +16.7% to +26.8% over two years and beat SPY each time, so RICH was wrong by the benchmark test.
- The tier added nothing: ACCUMULATE's median (+58.8%) and BUY's (+63.0%) are close. Over three years 47 of 52 cleared the hurdle and 48 beat SPY.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +26.9% | +4.4% to +46.9% | 18 | 11 | +16.9% | 29 |
| FY11E $2.15 (2011-01-07 to 2011-01-21) | 3 | +27.2% | +26.9% to +29.7% | 0 | 3 | +18.1% | 3 |
| FY11E $2.39 (2011-01-28 to 2011-04-15) | 12 | +24.6% | +12.5% to +28.4% | 0 | 8 | +14.5% | 8 |
| FY11E $2.55 (2011-04-21 to 2011-07-15) | 13 | +15.1% | +4.4% to +21.6% | 0 | 0 | +8.7% | 0 |
| FY11E $2.525 (2011-07-22 to 2011-10-28) | 15 | +36.3% | +11.7% to +46.9% | 11 | 0 | +25.5% | 11 |
| FY12E $2.9 (2011-11-04 to 2011-12-30) | 9 | +37.5% | +23.2% to +43.5% | 7 | 0 | +20.6% | 7 |
| latest print Q4 FY10 (2011-01-07 to 2011-01-21) | 3 | +27.2% | +26.9% to +29.7% | 0 | 3 | +18.1% | 3 |
| latest print Q1 FY11 (2011-01-28 to 2011-04-15) | 12 | +24.6% | +12.5% to +28.4% | 0 | 8 | +14.5% | 8 |
| latest print Q2 FY11 (2011-04-21 to 2011-07-15) | 13 | +15.1% | +4.4% to +21.6% | 0 | 0 | +8.7% | 0 |
| latest print Q3 FY11 (2011-07-22 to 2011-10-28) | 15 | +36.3% | +11.7% to +46.9% | 11 | 0 | +25.5% | 11 |
| latest print Q4 FY11 (2011-11-04 to 2011-12-30) | 9 | +37.5% | +23.2% to +43.5% | 7 | 0 | +20.6% | 7 |

- **CHEAP held on 29 of 52 dates.** None of the 13 dates on the Q2 FY11 print did (entries at $52-59, +4.4% to +21.6%); the August to December entries near $46-57 mostly did, by the hurdle: none of the 24 dates from
  2011-07-22 beat SPY.
- **Entries below the floor worked again:** 12 dates, median +41.4%, all held. The entry price ranked the returns (-0.80), as did Ratio B (-0.82) and the EPP gap (-0.77).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +25.6% | +16.8% to +51.1% | 18 | 0 | +20.6% | 18 |
| FY12E $2.9 (2012-01-06 to 2012-01-27) | 4 | +33.5% | +30.6% to +33.5% | 3 | 0 | +17.9% | 3 |
| FY12E $3.46 (2012-02-03 to 2012-04-13) | 11 | +22.5% | +17.9% to +25.6% | 0 | 0 | +6.4% | 0 |
| FY12E $3.485 (2012-04-20 to 2012-07-13) | 13 | +44.6% | +24.7% to +51.1% | 11 | 0 | +26.3% | 11 |
| FY12E $3.44 (2012-07-20 to 2012-11-02) | 16 | +26.8% | +20.3% to +42.1% | 4 | 0 | +21.8% | 4 |
| FY13E $3.5 (2012-11-09 to 2012-12-28) | 8 | +19.6% | +16.8% to +29.5% | 0 | 0 | +23.5% | 0 |
| latest print Q4 FY11 (2012-01-06 to 2012-01-27) | 4 | +33.5% | +30.6% to +33.5% | 3 | 0 | +17.9% | 3 |
| latest print Q1 FY12 (2012-02-03 to 2012-04-13) | 11 | +22.5% | +17.9% to +25.6% | 0 | 0 | +6.4% | 0 |
| latest print Q2 FY12 (2012-04-20 to 2012-07-13) | 13 | +44.6% | +24.7% to +51.1% | 11 | 0 | +26.3% | 11 |
| latest print Q3 FY12 (2012-07-20 to 2012-11-02) | 16 | +26.8% | +20.3% to +42.1% | 4 | 0 | +21.8% | 4 |
| latest print Q4 FY12 (2012-11-09 to 2012-12-28) | 8 | +19.6% | +16.8% to +29.5% | 0 | 0 | +23.5% | 0 |

- **CHEAP held on 18 of 52 dates, all by the hurdle; no date beat SPY.** The label did not change while the results ran from +16.8% to +51.1%. The 10 dates below the floor all held (median +46.5%).
- **Within the year the graded output was right:** Ratio B -0.90 and the adjusted gap +0.74 with the two-year return. Over three years none cleared the hurdle or beat SPY.
- The $0.44 of spectrum gain in the FY2012 ranges made the multiple look about 2.5x lower than on continuing operations from February to November 2012; it moved no class.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 53 | +4.7% | -30.2% to +21.6% | 0 | 0 | +12.1% | 0 |
| FY13E $3.5 (2013-01-04 to 2013-01-25) | 4 | +19.2% | +14.7% to +21.6% | 0 | 0 | +19.5% | 0 |
| FY13E $3.71 (2013-02-01 to 2013-04-19) | 12 | +10.4% | -2.0% to +14.6% | 0 | 0 | +14.1% | 0 |
| FY13E $3.855 (2013-04-26 to 2013-07-19) | 13 | +12.1% | +6.3% to +15.9% | 0 | 0 | +16.0% | 0 |
| FY13E $3.94 (2013-07-26 to 2013-11-01) | 15 | -9.4% | -16.3% to +1.3% | 0 | 0 | +1.0% | 0 |
| FY14E $4.35 (2013-11-08 to 2013-12-31) | 9 | -27.4% | -30.2% to -15.8% | 0 | 0 | -11.8% | 0 |
| latest print Q4 FY12 (2013-01-04 to 2013-01-25) | 4 | +19.2% | +14.7% to +21.6% | 0 | 0 | +19.5% | 0 |
| latest print Q1 FY13 (2013-02-01 to 2013-04-19) | 12 | +10.4% | -2.0% to +14.6% | 0 | 0 | +14.1% | 0 |
| latest print Q2 FY13 (2013-04-26 to 2013-07-19) | 13 | +12.1% | +6.3% to +15.9% | 0 | 0 | +16.0% | 0 |
| latest print Q3 FY13 (2013-07-26 to 2013-11-01) | 15 | -9.4% | -16.3% to +1.3% | 0 | 0 | +1.0% | 0 |
| latest print Q4 FY13 (2013-11-08 to 2013-12-31) | 9 | -27.4% | -30.2% to -15.8% | 0 | 0 | -11.8% | 0 |

- **CHEAP failed on all 53 dates.** The two-year return ran from +21.6% down to -30.2%, always 16.7pp or more behind SPY, and over three years no date did better than +9.2%.
- **The floor failed too:** 25 dates were below it (median +1.3%, none held). The multiple had settled at 15-18x, while the floor still rested on the lows of 2003-2008 at 17-26x.
- **BASE took one strong quarter for two years:** guided growth of 17-36% set BASE and BULL at +22% to +30% a year. The last nine dates, on the first guide back near 10%, did worst (median -27.4%).

## Across 2008-2013

| | Dates | Call held | Cleared 15%/yr hurdle | Beat SPY | A CHEAP label on every date |
|---|---|---|---|---|---|
| 2008-2009 | 105 | 69 | 35 | 46 | 69 |
| 2010-2013 | 209 | 97 | 81 | 63 | 99 |
| all | 314 | 166 | 116 | 109 | 168 |

- **The class carries almost no information.** It says CHEAP on 302 of 314 dates, and a CHEAP label on every date would have been right twice more often than the labels were. The other 12 dates are the weeks around
  FY2009's halved EPS.
- **The entry price ranked the results within each year** (-0.80 to -0.96 in every year), but that partly restates a price that ends each window at a similar level. Ratio B
  and the EPP gap ranked well in 2008, 2011 and 2012 but not in 2013, and across all six years they rank poorly (+0.13 and -0.37).
- **"Below the EPP floor" worked until it did not:** 48 of 74 such dates held; 48 of 49 to 2012 and 0 of 25 in 2013. A floor from ten years of lows follows a lasting fall in the multiple with a long delay.
- **Agreement of the eight variants was no evidence:** they agreed on 269 dates, of which 130 held; on the other 45, 36 held.
- **BULL prices were out of reach:** the two-year price landed nearest BEAR on 173 dates, BASE on 136 and BULL on 5.
- **The calls of this range changed little:** the guides with discontinued operations, the recast, the 14-week quarter and the licence settlements move no class. What makes the series CHEAP is older: the multiples of
  2002-2005 in the window and EPS growth measured from FY2002.
- Hypotheses only, to test on other tickers and periods and never to fold into QCOM's method or fact sheet: (1) after a stock's multiple has stayed below its ten-year median for three years, CHEAP against that median is
  weak evidence; (2) below-floor entries are good evidence only while the yearly lows are not falling; (3) BASE from one quarter's guide overstates two-year growth when it is above the EPS CAGR.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-12-26) | 51 | -25.9% | -37.0% to +4.4% | 0 | 0 | -27.4% | 0 |
| FY14E $4.35 (2014-01-10 to 2014-01-24) | 3 | -33.2% | -34.0% to -30.4% | 0 | 0 | -17.3% | 0 |
| FY14E $4.43 (2014-01-31 to 2014-04-17) | 12 | -30.0% | -37.0% to -25.5% | 0 | 0 | -21.9% | 0 |
| FY14E $4.47 (2014-04-25 to 2014-07-18) | 13 | -27.9% | -31.1% to -25.6% | 0 | 0 | -32.0% | 0 |
| FY14E $4.645 (2014-07-25 to 2014-10-31) | 15 | -11.4% | -15.3% to -0.2% | 0 | 0 | -28.8% | 0 |
| FY15E $4.48 (2014-11-07 to 2014-12-26) | 8 | -1.6% | -6.4% to +4.4% | 0 | 0 | -22.3% | 0 |
| latest print Q4 FY13 (2014-01-10 to 2014-01-24) | 3 | -33.2% | -34.0% to -30.4% | 0 | 0 | -17.3% | 0 |
| latest print Q1 FY14 (2014-01-31 to 2014-04-17) | 12 | -30.0% | -37.0% to -25.5% | 0 | 0 | -21.9% | 0 |
| latest print Q2 FY14 (2014-04-25 to 2014-07-18) | 13 | -27.9% | -31.1% to -25.6% | 0 | 0 | -32.0% | 0 |
| latest print Q3 FY14 (2014-07-25 to 2014-10-31) | 15 | -11.4% | -15.3% to -0.2% | 0 | 0 | -28.8% | 0 |
| latest print Q4 FY14 (2014-11-07 to 2014-12-26) | 8 | -1.6% | -6.4% to +4.4% | 0 | 0 | -22.3% | 0 |

- **CHEAP failed on all 51 dates,** as in 2013. The two-year return ran from +4.4% down to -37.0%, always 4.7pp or more behind SPY, and over three years no date did better than +2.3%.
- **The floor failed again:** 27 dates were below it, none held. The guide was calm (BASE +3.6% to +9.2% a year); the fall came from fiscal 2015's cut ranges, the NDRC charge and a lower multiple.
- The EPP gap ranked the year's returns best (-0.74), then the adjusted gap (+0.60) and the entry price (-0.56); Ratio B not at all (-0.04).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-02-06) | 6 | -6.9% | -18.5% to -0.7% | 0 | 0 | -18.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-02-13 to 2015-12-31) | 21 | -6.0% | -17.0% to +36.7% | 2 | 2 | -4.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2015-04-24 to 2015-12-04) | 14 | -7.7% | -16.7% to +31.6% | 0 | 1 | -10.0% | 2 |
| class RICH, legacy tier WATCHLIST (2015-07-24 to 2015-10-30) | 7 | -6.8% | -11.5% to -0.9% | 0 | 0 | -3.5% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2015-11-20 to 2015-12-24) | 5 | +46.4% | +39.3% to +48.1% | 5 | 5 | +17.6% | 5 |
| FY15E $4.48 (2015-01-02 to 2015-01-23) | 4 | -6.5% | -18.5% to -0.7% | 0 | 0 | -19.1% | 0 |
| FY15E $4.19 (2015-01-30 to 2015-02-06) | 2 | -7.9% | -14.4% to -7.9% | 0 | 0 | -6.2% | 0 |
| FY15E $3.66 (2015-02-13 to 2015-04-17) | 10 | -12.4% | -17.0% to -8.9% | 0 | 0 | -13.5% | 0 |
| FY15E $3.48 (2015-04-24 to 2015-07-17) | 13 | -8.1% | -16.7% to -4.7% | 0 | 0 | -11.7% | 0 |
| FY15E $3.175 (2015-07-24 to 2015-10-30) | 15 | -1.6% | -11.5% to +4.9% | 0 | 0 | +0.7% | 7 |
| FY16E $3.22 (2015-11-06 to 2015-12-31) | 9 | +39.3% | +24.9% to +48.1% | 7 | 8 | +14.8% | 9 |
| latest print Q4 FY14 (2015-01-02 to 2015-01-23) | 4 | -6.5% | -18.5% to -0.7% | 0 | 0 | -19.1% | 0 |
| latest print Q1 FY15 (2015-01-30 to 2015-04-17) | 12 | -12.4% | -17.0% to -7.9% | 0 | 0 | -13.5% | 0 |
| latest print Q2 FY15 (2015-04-24 to 2015-07-17) | 13 | -8.1% | -16.7% to -4.7% | 0 | 0 | -11.7% | 0 |
| latest print Q3 FY15 (2015-07-24 to 2015-10-30) | 15 | -1.6% | -11.5% to +4.9% | 0 | 0 | +0.7% | 7 |
| latest print Q4 FY15 (2015-11-06 to 2015-12-31) | 9 | +39.3% | +24.9% to +48.1% | 7 | 8 | +14.8% | 9 |

- **RICH held on all 7 dates, FAIR on 4 of 35, CHEAP on 5 of 11.** The six CHEAP dates before the NDRC release failed (-18.5% to -0.7%); the five of November and December, at $47-50, all cleared the hurdle.
- **The NDRC charge in the EPS ranges helped the labels here:** on the 38 dates from 2015-02-13 to 2015-10-30 no date cleared the hurdle or beat SPY, so the 30 CHEAP labels that the ranges without the charge would
  give would all have failed. One stretch, not evidence for the encoding.
- **The entry price ranked the year** (-0.85), Ratio B and the adjusted gap did not (-0.22 and -0.09).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2016-01-08 to 2016-01-29) | 4 | +53.8% | +51.8% to +58.0% | 4 | 2 | +24.1% | 4 |
| class CHEAP, legacy tier BUY (2016-02-05 to 2016-02-12) | 2 | +57.0% | +50.0% to +57.0% | 2 | 2 | +30.5% | 2 |
| class FAIR, legacy tier ACCUMULATE (2016-02-19 to 2016-04-29) | 5 | +14.2% | +9.9% to +39.9% | 1 | 0 | +15.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2016-02-26 to 2016-12-30) | 18 | +16.2% | -5.7% to +38.1% | 1 | 0 | +10.4% | 5 |
| class RICH, legacy tier AVOID (2016-07-22 to 2016-12-09) | 17 | +11.8% | -12.4% to +26.5% | 0 | 0 | -5.5% | 17 |
| class FAIR, legacy tier AVOID (2016-11-04 to 2016-12-23) | 6 | -6.3% | -11.0% to +1.8% | 0 | 0 | -6.3% | 0 |
| FY16E $3.22 (2016-01-08 to 2016-10-28) | 43 | +15.0% | -2.0% to +58.0% | 8 | 4 | +8.6% | 28 |
| FY17E $3.81 (2016-11-04 to 2016-12-30) | 9 | -8.3% | -12.4% to +1.8% | 0 | 0 | -7.0% | 2 |
| latest print Q4 FY15 (2016-01-08 to 2016-01-22) | 3 | +52.1% | +51.8% to +53.8% | 3 | 1 | +24.0% | 3 |
| latest print Q1 FY16 (2016-01-29 to 2016-04-15) | 12 | +31.3% | +13.8% to +58.0% | 5 | 3 | +14.6% | 10 |
| latest print Q2 FY16 (2016-04-22 to 2016-07-15) | 13 | +14.9% | +6.1% to +20.9% | 0 | 0 | +8.6% | 0 |
| latest print Q3 FY16 (2016-07-22 to 2016-10-28) | 15 | +12.3% | -2.0% to +26.5% | 0 | 0 | -5.5% | 15 |
| latest print Q4 FY16 (2016-11-04 to 2016-12-30) | 9 | -8.3% | -12.4% to +1.8% | 0 | 0 | -7.0% | 2 |

- **The six CHEAP dates of January and February, at $44-48, all held** (median +53.8%), and all were below the floor. **RICH held on all 17 dates** (July to December, -12.4% to +26.5%).
- **FAIR held on 7 of 29.** Its misses are returns too low for a fair price (a median of +14.8% against a hurdle of +32.2%).
- Entry price -0.77, Ratio B -0.60. Only 4 dates beat SPY over two years.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2017-01-06 to 2017-01-13) | 2 | -6.5% | -7.0% to -6.5% | 0 | 0 | -6.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-01-20 to 2017-06-02) | 4 | +22.4% | -4.7% to +49.6% | 1 | 3 | +7.7% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2017-01-27 to 2017-10-27) | 29 | +50.5% | +0.3% to +71.2% | 21 | 21 | +19.8% | 21 |
| class CHEAP, legacy tier WATCHLIST (2017-02-24 to 2017-07-14) | 8 | +28.8% | -0.6% to +40.3% | 2 | 4 | +9.9% | 4 |
| class RICH, legacy tier AVOID (2017-11-03 to 2017-12-29) | 9 | +43.2% | +30.2% to +53.2% | 8 | 9 | +8.4% | 0 |
| FY17E $3.81 (2017-01-06 to 2017-10-27) | 43 | +44.4% | -7.0% to +71.2% | 24 | 28 | +12.1% | 27 |
| FY18E $1.65 (2017-11-03 to 2017-12-29) | 9 | +43.2% | +30.2% to +53.2% | 8 | 9 | +8.4% | 0 |
| latest print Q4 FY16 (2017-01-06 to 2017-01-20) | 3 | -6.5% | -7.0% to -4.7% | 0 | 0 | -6.4% | 0 |
| latest print Q1 FY17 (2017-01-27 to 2017-04-13) | 12 | +3.4% | -0.6% to +16.9% | 0 | 0 | +5.2% | 0 |
| latest print Q2 FY17 (2017-04-21 to 2017-07-14) | 13 | +46.5% | +21.2% to +71.2% | 9 | 13 | +11.0% | 12 |
| latest print Q3 FY17 (2017-07-21 to 2017-10-27) | 15 | +55.8% | +44.4% to +67.4% | 15 | 15 | +25.6% | 15 |
| latest print Q4 FY17 (2017-11-03 to 2017-12-29) | 9 | +43.2% | +30.2% to +53.2% | 8 | 9 | +8.4% | 0 |

- **CHEAP held on 25 of 37 dates:** none of the 12 on the Q1 FY17 print (-0.6% to +16.9%, windows that end in early 2019), all 25 from 2017-04-21 on (+28.8% to +71.2%, windows that end after April 2019).
- **The RICH calls on FY2017's $1.65 failed on all 9 dates:** +30.2% to +53.2% over two years, all ahead of SPY, and +114.9% to +158.8% over three. An EPS cut by fines and an award made the multiple look high.
- **The stale $3.81 did no harm:** the 25 dates that the last four quarters' EPS would call RICH and the 12 it would call FAIR are the 37 CHEAP dates; 25 of those held.

## Across 2008-2017

| | Dates | Call held | Cleared 15%/yr hurdle | Beat SPY | A CHEAP label on every date |
|---|---|---|---|---|---|
| 2008-2009 | 105 | 69 | 35 | 46 | 69 |
| 2010-2013 | 209 | 97 | 81 | 63 | 99 |
| 2014-2017 | 208 | 73 | 47 | 49 | 53 |
| all | 522 | 239 | 163 | 158 | 221 |

- **2014-2017 is the first range in which the class adds something:** 73 held against 53 for CHEAP on every date. The gain is RICH (24 of 33 held); CHEAP held on 36 of 105 and FAIR on 13 of 70.
- **But the classes do not rank the returns:** the median two-year return is -0.8% for CHEAP, +0.2% for FAIR and +12.3% for RICH in this range.
- **The entry price ranked them** (-0.84 across the range, -0.56 to -0.85 within each year), which partly restates a price that ends each window at a similar level. Ratio B changes sign (+0.36 across the range).
- **"Below the EPP floor":** 36 of 73 such dates held; 0 of 27 in 2014, 36 of 46 after it. From 2013 to early February 2015, 54 such dates in a row failed.
- **The eight variants:** 34 of 83 dates with one class among them held, 28 of 68 with two, 11 of 57 with three. Full agreement added nothing over two classes; three classes went with the weakest calls.
- **Where the price landed after two years:** nearest BASE on 130 dates, BEAR 43, BULL 34, XBULL 1.
- **The close calls of this range did not decide it:** FY2017 kept or left out moves one class, the unfiled April 2017 update none.
- Hypotheses only, to test on other tickers and periods and never to fold into QCOM's method or fact sheet: (1) RICH on an EPS that holds large fines is weak evidence when most of the year's fall is those fines;
  (2) a class that rests on a last-full-year EPS is as good as that EPS, whichever way it errs; (3) the two-year windows of 2017 split on one date in April 2019, so many dates share one event: count them as few cases.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +59.9% | +14.5% to +191.2% | 47 | 52 | +36.5% | 0 |
| FY18E $1.65 (2018-01-05 to 2018-11-02) | 44 | +55.8% | +14.5% to +110.0% | 39 | 44 | +31.2% | 0 |
| FY19E $1.65 (2018-11-09 to 2018-12-28) | 8 | +169.4% | +160.3% to +191.2% | 8 | 8 | +73.4% | 0 |
| latest print Q4 FY17 (2018-01-05 to 2018-01-26) | 4 | +45.6% | +38.0% to +48.2% | 4 | 4 | +8.4% | 0 |
| latest print Q1 FY18 (2018-02-02 to 2018-04-20) | 12 | +40.4% | +14.5% to +54.1% | 7 | 12 | +29.1% | 0 |
| latest print Q2 FY18 (2018-04-27 to 2018-07-20) | 13 | +58.4% | +39.5% to +69.3% | 13 | 13 | +38.4% | 0 |
| latest print Q3 FY18 (2018-07-27 to 2018-11-02) | 15 | +76.3% | +55.8% to +110.0% | 15 | 15 | +25.6% | 0 |
| latest print Q4 FY18 (2018-11-09 to 2018-12-28) | 8 | +169.4% | +160.3% to +191.2% | 8 | 8 | +73.4% | 0 |

- **RICH failed on all 52 dates.** The two-year return ran from +14.5% to +191.2%, every date beat SPY by 12.3pp or more and 47 cleared the hurdle; over three years all 52 did both.
- **The label rested on FY2017's $1.65,** an EPS cut by two fines and an award, and stayed on it after FY2018 left the history as a loss. The price was 31-46x that figure and never near the EPP floor ($24.75).
- The eight dates of November and December 2018, at $55-58, did best (median +169.4%): their two years end after the settlement with Apple and the first 5G phones. Nothing in the model could see either.
- No measure ranked the year's returns (entry price -0.05, Ratio B +0.05, EPP gap -0.05).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 47 | +104.8% | +56.1% to +235.9% | 47 | 47 | +80.6% | 0 |
| class RICH, legacy tier WATCHLIST (2019-05-24 to 2019-06-21) | 5 | +107.3% | +91.3% to +108.9% | 5 | 5 | +87.6% | 0 |
| FY19E $1.65 (2019-01-04 to 2019-01-25) | 4 | +193.4% | +171.3% to +230.3% | 4 | 4 | +90.0% | 0 |
| FY19E $1.64 (2019-02-01 to 2019-11-01) | 40 | +97.6% | +56.1% to +235.9% | 40 | 40 | +82.9% | 0 |
| FY20E $3.59 (2019-11-08 to 2019-12-27) | 8 | +115.6% | +81.9% to +126.1% | 8 | 8 | +63.6% | 0 |
| latest print Q4 FY18 (2019-01-04 to 2019-01-25) | 4 | +193.4% | +171.3% to +230.3% | 4 | 4 | +90.0% | 0 |
| latest print Q1 FY19 (2019-02-01 to 2019-04-26) | 13 | +150.3% | +66.3% to +235.9% | 13 | 13 | +107.0% | 0 |
| latest print Q2 FY19 (2019-05-03 to 2019-07-26) | 13 | +92.7% | +56.1% to +108.9% | 13 | 13 | +78.0% | 0 |
| latest print Q3 FY19 (2019-08-02 to 2019-11-01) | 14 | +89.5% | +67.5% to +116.4% | 14 | 14 | +82.6% | 0 |
| latest print Q4 FY19 (2019-11-08 to 2019-12-27) | 8 | +115.6% | +81.9% to +126.1% | 8 | 8 | +63.6% | 0 |

- **RICH failed on all 52 dates again,** and by more: +56.1% to +235.9%, every date over the hurdle and ahead of SPY.
- **The price after the Apple settlement was called RICH at 40-54x FY2017's $1.64** and then returned a median of +92.7% to +97.6%. The 13 dates on the Q2 FY19 print, whose BASE of +75.5% a year came from a one-off payment, were no better called.
- FY2019's $3.59, from November, cut the multiple in half and moved no label: the window's 75th percentile was 21x.
- The EPP gap and the entry price ranked the year (-0.77 and -0.73): the lower the price, the better, as so often in this series.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-07-24) | 29 | +90.2% | +40.4% to +145.2% | 29 | 29 | +72.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +161.5% | +161.5% to +161.5% | 1 | 1 | +146.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-07-31 to 2020-12-11) | 10 | +21.3% | -13.6% to +43.8% | 4 | 4 | +33.1% | 6 |
| class RICH, legacy tier WATCHLIST (2020-08-28 to 2020-12-31) | 13 | -10.5% | -24.1% to +21.7% | 0 | 1 | +16.0% | 12 |
| FY20E $3.59 (2020-01-03 to 2020-10-30) | 44 | +79.0% | -10.5% to +161.5% | 34 | 35 | +68.6% | 9 |
| FY21E $4.52 (2020-11-06 to 2020-12-31) | 9 | -16.7% | -24.1% to -10.3% | 0 | 0 | -0.8% | 9 |
| latest print Q4 FY19 (2020-01-03 to 2020-01-31) | 5 | +102.2% | +95.6% to +120.0% | 5 | 5 | +63.7% | 0 |
| latest print Q1 FY20 (2020-02-07 to 2020-04-24) | 12 | +108.0% | +81.7% to +161.5% | 12 | 12 | +98.6% | 0 |
| latest print Q2 FY20 (2020-05-01 to 2020-07-24) | 13 | +65.6% | +40.4% to +91.7% | 13 | 13 | +72.2% | 0 |
| latest print Q3 FY20 (2020-07-31 to 2020-10-30) | 14 | +17.9% | -10.5% to +43.8% | 4 | 5 | +31.5% | 9 |
| latest print Q4 FY20 (2020-11-06 to 2020-12-31) | 9 | -16.7% | -24.1% to -10.3% | 0 | 0 | -0.8% | 9 |

- **The year splits at the start of September.** All 35 dates to 2020-08-28 failed (+21.7% to +161.5%, all ahead of SPY). All 18 from 2020-09-04 held (-24.1% to +21.3%, none ahead of SPY).
- The one FAIR date, 2020-03-20, at the low of $60.91, returned +161.5%: too cautious as well.
- **The class stayed RICH through a price that rose from $61 to $158,** so the split comes from the later path of the price, not from the label. The entry price ranked the year (-0.90).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-07-23) | 21 | -8.9% | -22.8% to -0.3% | 0 | 0 | -8.5% | 21 |
| class RICH, legacy tier AVOID (2021-02-05 to 2021-10-29) | 16 | -12.9% | -21.4% to -3.6% | 0 | 0 | -11.6% | 16 |
| class RICH, legacy tier ACCUMULATE (2021-05-14 to 2021-06-18) | 6 | -9.6% | -16.0% to -3.4% | 0 | 0 | -6.9% | 6 |
| class FAIR, legacy tier WATCHLIST (2021-11-05 to 2021-12-31) | 9 | -23.0% | -26.8% to -15.6% | 0 | 0 | -33.2% | 0 |
| FY21E $4.52 (2021-01-08 to 2021-10-29) | 43 | -11.0% | -22.8% to -0.3% | 0 | 0 | -9.5% | 43 |
| FY22E $7.87 (2021-11-05 to 2021-12-31) | 9 | -23.0% | -26.8% to -15.6% | 0 | 0 | -33.2% | 0 |
| latest print Q4 FY20 (2021-01-08 to 2021-01-29) | 4 | -19.9% | -22.8% to -11.0% | 0 | 0 | -13.0% | 4 |
| latest print Q1 FY21 (2021-02-05 to 2021-04-23) | 12 | -4.6% | -9.0% to -0.3% | 0 | 0 | -5.8% | 12 |
| latest print Q2 FY21 (2021-04-30 to 2021-07-23) | 13 | -12.4% | -16.9% to -3.4% | 0 | 0 | -8.3% | 13 |
| latest print Q3 FY21 (2021-07-30 to 2021-10-29) | 14 | -12.9% | -21.4% to -7.7% | 0 | 0 | -11.7% | 14 |
| latest print Q4 FY21 (2021-11-05 to 2021-12-31) | 9 | -23.0% | -26.8% to -15.6% | 0 | 0 | -33.2% | 0 |

- **RICH held on all 43 dates** (-22.8% to -0.3%, none ahead of SPY) and **FAIR failed on all 9** (-26.8% to -15.6%).
- The change to FAIR on 2021-11-05 came from FY2021's $7.87, a peak year: the multiple fell from 29x to 21x, and the label improved just before the worst two-year returns of the year.
- The entry price ranked the year (-0.63); Ratio B did not (-0.15).

## Across 2008-2021

| | Dates | Call held | Cleared 15%/yr hurdle | Beat SPY | A CHEAP label on every date |
|---|---|---|---|---|---|
| 2008-2009 | 105 | 69 | 35 | 46 | 69 |
| 2010-2013 | 209 | 97 | 81 | 63 | 99 |
| 2014-2017 | 208 | 73 | 47 | 49 | 53 |
| 2018-2021 | 209 | 61 | 133 | 139 | 139 |
| all | 731 | 300 | 296 | 297 | 360 |

- **2018-2021 is the range where the class did most harm:** 61 of 209 held, against 139 for CHEAP on every date. RICH held on 61 of 199, FAIR on none of 10, and there was no CHEAP date at all.
- **The calls came in three blocks, not 209 cases:** 139 dates in a row failed (to 2020-08-28), 61 held (2020-09-04 to 2021-10-29), 9 failed. One rise and one fall of the share price decide them.
- **Over the whole series the classes rank the returns the wrong way round:** the median two-year return is +21.6% for CHEAP, +1.8% for FAIR and +46.4% for RICH.
- **The entry price ranked this range** (-0.76), Ratio B with the wrong sign (+0.50), the adjusted gap weakly (-0.42), the EPP gap not at all (+0.05).
- **"Below the EPP floor"** never came up in this range; over the series 84 of 147 such dates held.
- **The eight variants:** 23 of 132 dates with one class among them held, 17 of 53 with two, 21 of 24 with three. Full agreement went with the weakest calls here, the reverse of 2014-2017.
- **Where the price landed after two years:** nearest BULL on 72 dates, XBULL 66, BASE 55, BEAR 16.
- **What the disclosed calls would have done,** in hindsight only: leaving FY2017 out as well turns 89 RICH dates of this range into FAIR or CHEAP. That is no reason to
  change the rule, which was set and applied before these outcomes were read, and which the same data cannot test.
- Hypotheses only, to test on other tickers and periods and never to fold into QCOM's method or fact sheet: (1) RICH on a last-full-year EPS that large fines have cut, or that follows a year left out as a loss, is weak evidence;
  (2) a guided quarter that holds a one-off settlement makes a poor two-year growth rate; (3) an improvement in class that comes from a record EPS says little about the next two years.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2022-01-07 to 2022-01-28) | 4 | -6.0% | -22.5% to -4.2% | 0 | 0 | -27.2% | 0 |
| class CHEAP, legacy tier WATCHLIST (2022-02-04 to 2022-08-12) | 2 | +11.8% | -17.7% to +11.8% | 0 | 0 | +1.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-11 to 2022-09-09) | 14 | +16.4% | -5.8% to +40.8% | 1 | 0 | -2.1% | 1 |
| class CHEAP, legacy tier BUY (2022-04-01 to 2022-12-30) | 32 | +46.5% | +21.0% to +88.9% | 27 | 16 | +27.0% | 31 |
| FY22E $7.87 (2022-01-07 to 2022-10-28) | 43 | +29.6% | -22.5% to +88.9% | 19 | 15 | -0.7% | 23 |
| FY23E $11.41 (2022-11-04 to 2022-12-30) | 9 | +43.5% | +33.8% to +60.8% | 9 | 1 | +43.1% | 9 |
| latest print Q4 FY21 (2022-01-07 to 2022-01-28) | 4 | -6.0% | -22.5% to -4.2% | 0 | 0 | -27.2% | 0 |
| latest print Q1 FY22 (2022-02-04 to 2022-04-22) | 12 | +12.4% | -17.7% to +31.6% | 0 | 4 | -18.3% | 4 |
| latest print Q2 FY22 (2022-04-29 to 2022-07-22) | 13 | +55.0% | +25.6% to +88.9% | 11 | 10 | +3.1% | 11 |
| latest print Q3 FY22 (2022-07-29 to 2022-10-28) | 14 | +40.8% | +9.3% to +67.7% | 8 | 1 | +27.0% | 8 |
| latest print Q4 FY22 (2022-11-04 to 2022-12-30) | 9 | +43.5% | +33.8% to +60.8% | 9 | 1 | +43.1% | 9 |

- **CHEAP held on 32 of 48 dates, by the hurdle more than the market:** 28 cleared it and 16 beat SPY. Of the first 12 (February to April 2022, at $133-179) four held, and none cleared the hurdle.
- **The four FAIR dates of January failed** (-22.5% to -4.2%).
- **The entry price ranked the year** (-0.81), and here the model's own measures did too: Ratio B -0.82, the EPP gap -0.77, the adjusted gap +0.49. The label, one word all year, did not.
- Over three years 9 of 52 cleared the hurdle and none beat SPY.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-10-27) | 43 | +37.7% | +9.0% to +82.7% | 32 | 5 | +42.4% | 32 |
| class RICH, legacy tier AVOID (2023-11-03 to 2023-12-29) | 9 | +34.2% | +24.7% to +56.9% | 6 | 0 | +22.4% | 3 |
| FY23E $11.41 (2023-01-06 to 2023-10-27) | 43 | +37.7% | +9.0% to +82.7% | 32 | 5 | +42.4% | 32 |
| FY24E $6.52 (2023-11-03 to 2023-12-29) | 9 | +34.2% | +24.7% to +56.9% | 6 | 0 | +22.4% | 3 |
| latest print Q4 FY22 (2023-01-06 to 2023-01-27) | 4 | +39.2% | +33.2% to +44.2% | 4 | 0 | +42.9% | 4 |
| latest print Q1 FY23 (2023-02-03 to 2023-04-28) | 13 | +32.0% | +9.0% to +40.3% | 6 | 0 | +40.4% | 6 |
| latest print Q2 FY23 (2023-05-05 to 2023-07-28) | 13 | +36.1% | +29.5% to +53.2% | 10 | 2 | +39.8% | 10 |
| latest print Q3 FY23 (2023-08-04 to 2023-10-27) | 13 | +54.9% | +26.9% to +82.7% | 12 | 3 | +43.7% | 12 |
| latest print Q4 FY23 (2023-11-03 to 2023-12-29) | 9 | +34.2% | +24.7% to +56.9% | 6 | 0 | +22.4% | 3 |

- **CHEAP held on 32 of 43 dates, all by the hurdle;** only 5 beat SPY. All 43 were below the EPP floor (median +37.7%).
- **RICH held on 3 of 9:** six cleared the hurdle, though all nine lagged SPY. The label turned on 2023-11-03, when fiscal 2023's $6.52 replaced $11.41, and the price rose 30% to 57% over the next two years with dividends in all but two cases.
- Entry price -0.70, EPP gap -0.63, Ratio B -0.62.

## 2024 (51 of 52 dates scored)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-08) | 45 | +1.6% | -22.0% to +34.0% | 1 | 0 | -3.1% | 44 |
| class FAIR, legacy tier WATCHLIST (2024-11-15 to 2024-12-20) | 6 | +11.9% | +0.2% to +17.6% | 0 | 0 | +7.2% | 2 |
| FY24E $6.52 (2024-01-05 to 2024-11-01) | 44 | +2.4% | -22.0% to +34.0% | 1 | 0 | -3.1% | 43 |
| FY25E $8.94 (2024-11-08 to 2024-12-20) | 7 | +6.0% | +0.2% to +17.6% | 0 | 0 | +6.9% | 3 |
| latest print Q4 FY23 (2024-01-05 to 2024-01-26) | 4 | +25.6% | +7.1% to +34.0% | 1 | 0 | +14.6% | 3 |
| latest print Q1 FY24 (2024-02-02 to 2024-04-26) | 13 | -9.2% | -22.0% to +12.6% | 0 | 0 | -5.9% | 13 |
| latest print Q2 FY24 (2024-05-03 to 2024-07-26) | 13 | +2.4% | -10.9% to +26.0% | 0 | 0 | -18.4% | 13 |
| latest print Q3 FY24 (2024-08-02 to 2024-11-01) | 14 | +7.4% | -3.3% to +22.9% | 0 | 0 | -0.0% | 14 |
| latest print Q4 FY24 (2024-11-08 to 2024-12-20) | 7 | +6.0% | +0.2% to +17.6% | 0 | 0 | +6.9% | 3 |

- **RICH held on 44 of 45 dates,** the best run of the label in the series: -22.0% to +34.0% over two years, every date behind SPY by 5.8pp or more.
- **FAIR held on 2 of 6:** its returns (+0.2% to +17.6%) trailed a market that rose far more.
- Within the year nothing ranked the returns well (entry price -0.12, Ratio B -0.42).

## 2025 and 2026 (103 dates, no two-year result yet)

- One year on, 51 dates of 2025 have a result: median +6.3% (-16.3% to +75.3%); 14 cleared 15% and 12 beat SPY.
- By class, over one year from 2024-12-27: RICH 23 dates, median +4.0%, 2 ahead of SPY; FAIR 25, +15.5%, 10 ahead; CHEAP 4 (April 2025), +2.3%, none ahead.
- The seven CHEAP dates from 2026-11-06 rest on the tax benefit in fiscal 2026's EPS (RICH without it). They have no result at all yet, and are the cleanest test of the one-off rule this series will give.

## Across 2008-2026

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 498 | 256 (51%) | 49% | +26.6% | -10.9 | 31% |
| FAIR | 100 | 25 (25%) | 34% | +1.0% | -21.8 | 17% |
| RICH | 288 | 132 (46%) | 51% | +34.2% | +7.3 | 52% |
| All | 886 | 413 (47%) |  | +23.9% | -11.0 | 36% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.17-56.37 | 53/0/0 | -2.7% | +0.9 | 9 | 30 of 53 |
| 2009 | 33.43-47.40 | 43/9/0 | +31.9% | -8.9 | 26 | 39 of 52 |
| 2010 | 32.37-49.49 | 49/1/2 | +59.8% | +29.0 | 45 | 50 of 52 |
| 2011 | 46.52-59.36 | 52/0/0 | +26.9% | -10.1 | 18 | 29 of 52 |
| 2012 | 54.98-68.06 | 52/0/0 | +25.6% | -15.2 | 18 | 18 of 52 |
| 2013 | 60.67-74.25 | 53/0/0 | +4.7% | -28.8 | 0 | 0 of 53 |
| 2014 | 69.26-81.32 | 51/0/0 | -25.9% | -36.8 | 0 | 0 of 51 |
| 2015 | 47.43-74.42 | 11/35/7 | -6.8% | -28.8 | 7 | 16 of 53 |
| 2016 | 44.02-68.52 | 6/29/17 | +14.3% | -20.4 | 8 | 30 of 52 |
| 2017 | 49.64-68.91 | 37/6/9 | +43.3% | +20.1 | 32 | 27 of 52 |
| 2018 | 51.11-75.09 | 0/0/52 | +59.3% | +44.0 | 47 | 0 of 52 |
| 2019 | 49.61-94.03 | 0/0/52 | +106.0% | +51.5 | 52 | 0 of 52 |
| 2020 | 60.91-157.62 | 0/1/52 | +52.9% | +26.9 | 34 | 18 of 53 |
| 2021 | 126.55-185.00 | 0/9/43 | -12.9% | -16.6 | 0 | 43 of 52 |
| 2022 | 106.69-188.69 | 48/4/0 | +34.0% | -9.1 | 28 | 32 of 52 |
| 2023 | 103.62-144.63 | 43/0/9 | +36.2% | -10.4 | 38 | 35 of 52 |
| 2024 | 136.73-215.33 | 0/6/45 | +2.7% | -36.9 | 1 | 46 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 424 | +24.5% | -12.3 | 25% |
| tier ACCUMULATE | 115 | +26.4% | -2.3 | 48% |
| tier WATCHLIST | 115 | -4.2% | -18.4 | 16% |
| tier AVOID | 232 | +45.0% | +20.2 | 59% |
| price below the EPP floor | 200 | +39.6% | -9.6 | 30% |
| price above the EPP floor | 686 | +20.4% | -12.2 | 38% |
| CHEAP on the highest EPS of the history | 312 | +22.2% | -15.8 | 13% |
| CHEAP on a lower EPS | 186 | +39.5% | +6.2 | 60% |
| label holds in every robustness variant | 605 | +31.6% | -6.6 | 40% |
| label changes in some variant | 281 | +1.9% | -19.0 | 27% |

- **The class adds nothing over the whole series.** It was right on 413 of 886 scored dates (47%). CHEAP on every date would have been right on 431, RICH on every date on 455.
- **The five ranges disagree.** Held against CHEAP on every date: 69 and 69 (2008-2009), 97 and 99 (2010-2013), 73 and 53 (2014-2017), 61 and 139 (2018-2021), 113 and 71 of 155 (2022-2024). The last range is the best of the
  five and the one before it the worst; neither says how the next one goes.
- **CHEAP trailed the index:** it beat SPY on 152 of 498 dates, with a median of -10.9 points. RICH beat it on 149 of 288, nearly all of them in 2017-2020.
- **What the EPS in use was mattered more than the label.** CHEAP on an EPS that is the highest of the history held on 120 of 312 dates; on a lower EPS, 136 of 186. RICH on a record EPS held on all 52 dates; on a lower one, 80 of
  236. The seven dates at the end are CHEAP on a record EPS.
- **The entry price ranked the two-year return in every one of the 17 years** (-0.30 over the whole series). That partly restates a price that ends each window at a similar level. P/E percentile, EPP gap and Ratio B had the right
  sign in 14 to 16 years and no useful rank across years.
- **"Below the EPP floor":** 126 of 200 such dates held and 124 cleared the hurdle, but only 60 beat SPY. The run of 2013-2014 failed on all 52, that of 2022-2023 held on 42 of 53.
- **Weekly dates are not independent cases.** The long blocks (139 failures in a row to August 2020, 61 hits after it) come from a handful of moves in one share price: the settlement with Apple, the first 5G phones, the
  downturn of 2022 and the rise of 2024. Count them as a handful of cases, not 886.
- **What the disclosed calls did cannot be scored yet:** the choices on fiscal 2025 and 2026 touch dates from November 2025 only.
- Hypotheses only, to test on other tickers and periods and never to fold into QCOM's method or fact sheet: (1) CHEAP on a record EPS of a business with a cycle is weak evidence, RICH on it is strong evidence; (2) a label that
  changes because one full-year EPS replaces another says more about the two years behind than the two ahead; (3) a tax item that reverses within a year should be read in both years or in neither.
