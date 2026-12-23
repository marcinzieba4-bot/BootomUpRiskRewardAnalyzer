# KO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 KO weekly dates from 2008-01-04 to 2009-12-31, all The Coca-Cola Company (NYSE: KO); 2010-2013 has its own part below.
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (`bcab8f2da`), on 2026-12-23.
The tables come from `retro/generators/ko/findings_tables.py`. Weekly dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- Every date is CHEAP with tier BUY, so the class never separated one date from another. The 2-year call held on 105 of 105 dates, on a test
  that a CHEAP call passes by beating SPY or by clearing the hurdle.
- The median 2-year total return is +32.7%. 53 of 105 dates cleared the 15%/yr hurdle (12 of 2008's 52, 41 of 2009's 53), and 83 beat SPY.
- Two years later the stock stood nearest the BASE scenario on 84 dates and BEAR on 21, never BULL.
- Over three years 11 of 2008's dates and 40 of 2009's cleared the hurdle.
- Worst drawdown within two years: -42.3% for early 2008 dates, -17.5% at most for 2009 dates.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +3.6% | -6.8% to +56.1% | 12 | 51 | -0.6% | 52 |
| FY07E $2.37 (FY06's) (2008-01-04 to 2008-02-08) | 6 | -2.7% | -6.8% to -1.5% | 0 | 6 | -16.1% | 6 |
| FY08E $2.70 (FY07's) (2008-02-14 to 2008-12-26) | 46 | +8.3% | -6.5% to +56.1% | 12 | 45 | +1.1% | 46 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -2.7% | -6.8% to -1.5% | 0 | 6 | -16.1% | 6 |
| latest print Q4 2007 (2008-02-14 to 2008-04-11) | 9 | -2.9% | -5.0% to +0.5% | 0 | 9 | -13.8% | 9 |
| latest print Q1 2008 (2008-04-17 to 2008-07-11) | 13 | -0.9% | -6.5% to +10.8% | 0 | 13 | -6.0% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +12.7% | +7.2% to +51.2% | 1 | 13 | +3.6% | 13 |
| latest print Q3 2008 (2008-10-16 to 2008-12-26) | 11 | +47.7% | +38.2% to +56.1% | 11 | 10 | +25.6% | 11 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +45.8% | +18.8% to +75.5% | 41 | 32 | +28.3% | 53 |
| FY08E $2.70 (FY07's) (2009-01-02 to 2009-02-06) | 6 | +51.8% | +48.7% to +56.8% | 6 | 2 | +31.5% | 6 |
| FY09E $3.15 (FY08's) (2009-02-13 to 2009-12-31) | 47 | +42.3% | +18.8% to +75.5% | 35 | 30 | +27.6% | 47 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +51.8% | +48.7% to +56.8% | 6 | 2 | +31.5% | 6 |
| latest print Q4 2008 (2009-02-13 to 2009-04-17) | 10 | +58.6% | +52.3% to +75.5% | 10 | 1 | +34.5% | 10 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +46.5% | +39.5% to +67.0% | 13 | 5 | +28.3% | 13 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +41.5% | +27.1% to +49.1% | 10 | 13 | +27.4% | 13 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +27.0% | +18.8% to +36.0% | 2 | 11 | +16.8% | 11 |

## Reading it (hypotheses)

- **CHEAP was too early in the first half of 2008.** The 28 dates to 2008-07-11 returned -6.8% to +10.8% over two years, none clearing the hurdle,
  with drawdowns of over 30%. They still beat a falling SPY on every date. "Cheap against its own decade" meant cheap against a window that still
  held 1998-2001's 27-76x earnings.
- **The distance to the EPP floor ranked the dates, where the class did not.** At or below the floor (60 dates) the median 2-year return was
  +47.5% and 53 cleared the hurdle; above it (45 dates) the median was -0.5% and none did. The rank correlation of the gap with the 2-year return is
  -0.93. This is one price cycle seen many times over: an absolute-return pattern to test elsewhere.
- **Against SPY the ranking turns round.** The deepest gaps were in February to April 2009, when KO returned +52% to +76% but beat SPY on only 1 of
  10 dates: the index rebounded harder. The gap's rank correlation with the excess return is +0.45. In this sample KO was the better holding
  relative to the index before the crash, not from the panic low.
- **BULL never landed.** BULL's price uses the window's 75th percentile (28-50x), against the 12-27x the stock traded at on these dates.
  Ratio B's BUY leans on that upside, so it was lenient in this range.
- **The five-year window** would have moved 44 dates to FAIR or RICH. This is not evidence for changing the rule.

# 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Scored only after the range's build, validation outputs, README section and firewall result were committed and pushed, on 2026-12-23. The dates
overlap heavily: 209 rows are about two independent two-year periods. SPY rose through nearly all of it.

## Overall

- **The switch from CHEAP to RICH pointed the right way.** The 109 CHEAP dates returned a median +28.1% over two years (range +15.0% to +65.2%); 38 cleared the 15%/yr
  hurdle and 72 beat SPY. The 95 RICH dates returned a median +13.2% (+0.3% to +25.9%); none cleared the hurdle and none beat SPY.
- The call held on 167 of 209 dates: 72 of 109 CHEAP, 95 of 95 RICH, 0 of 5 FAIR (KO trailed SPY by more than the 15 points FAIR allows).
- No date lost money over two years. RICH meant lagging the index, not falling.
- Over three years 26 dates cleared the hurdle and 27 beat SPY, all from 2010.
- Worst drawdown within two years: -15.3%.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +37.5% | +15.3% to +65.2% | 37 | 50 | +24.7% | 50 |
| FY09E $3.15 (FY08's) (2010-01-08 to 2010-02-05) | 5 | +31.6% | +25.5% to +35.1% | 2 | 5 | +23.4% | 5 |
| FY10E $3.06 (FY09's) (2010-02-10 to 2010-12-31) | 47 | +38.4% | +15.3% to +65.2% | 35 | 45 | +24.8% | 45 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +31.6% | +25.5% to +35.1% | 2 | 5 | +23.4% | 5 |
| latest print Q4 2009 (2010-02-10 to 2010-04-16) | 10 | +37.8% | +30.5% to +40.5% | 9 | 10 | +24.2% | 10 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +52.5% | +43.6% to +65.2% | 13 | 13 | +34.0% | 13 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +39.9% | +33.7% to +54.1% | 13 | 13 | +25.1% | 13 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | +22.0% | +15.3% to +28.6% | 0 | 9 | +14.2% | 9 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +25.3% | +15.0% to +33.0% | 1 | 22 | +16.2% | 22 |
| FY10E $3.06 (FY09's) (2011-01-07 to 2011-02-04) | 5 | +25.3% | +23.4% to +26.4% | 0 | 5 | +18.6% | 5 |
| FY11E $5.06 (FY10's) (2011-02-10 to 2011-12-30) | 47 | +25.1% | +15.0% to +33.0% | 1 | 17 | +15.6% | 17 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +25.3% | +23.4% to +26.4% | 0 | 5 | +18.6% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-21) | 11 | +26.6% | +22.0% to +31.6% | 0 | 11 | +16.2% | 11 |
| latest print Q1 2011 (2011-04-27 to 2011-07-15) | 12 | +30.2% | +24.0% to +33.0% | 1 | 6 | +15.5% | 6 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +18.8% | +15.0% to +26.8% | 0 | 0 | +15.3% | 0 |
| latest print Q3 2011 (2011-10-19 to 2011-12-30) | 11 | +23.2% | +21.0% to +31.2% | 0 | 0 | +16.7% | 0 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-02-08 to 2012-02-17) | 2 | +19.0% | +17.3% to +19.0% | 0 | 0 | +16.6% | 0 |
| class FAIR, legacy tier AVOID (2012-02-24 to 2012-03-09) | 3 | +16.6% | +14.9% to +17.1% | 0 | 0 | +15.2% | 0 |
| class RICH, legacy tier AVOID (2012-03-16 to 2012-12-28) | 42 | +15.4% | +2.8% to +25.9% | 0 | 0 | +5.4% | 42 |
| FY11E $5.06 (FY10's) (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| FY12E $3.69 (FY11's) (2012-02-08 to 2012-08-10) | 27 | +13.8% | +2.8% to +19.0% | 0 | 0 | +5.4% | 22 |
| FY12E $1.845 (FY11's) (2012-08-17 to 2012-08-17) | 1 | +9.1% | +9.1% to +9.1% | 0 | 0 | +0.2% | 1 |
| FY12E $1.85 (FY11's) (2012-08-24 to 2012-12-28) | 19 | +19.1% | +12.7% to +25.9% | 0 | 0 | +7.0% | 19 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| latest print Q4 2011 (2012-02-08 to 2012-04-13) | 10 | +15.1% | +10.0% to +19.0% | 0 | 0 | +14.6% | 5 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +13.8% | +11.2% to +17.9% | 0 | 0 | +3.8% | 13 |
| latest print Q2 2012 (2012-07-18 to 2012-10-12) | 13 | +15.4% | +2.8% to +22.3% | 0 | 0 | +3.9% | 13 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +21.6% | +14.8% to +25.9% | 0 | 0 | +8.9% | 11 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +9.7% | +0.3% to +23.2% | 0 | 0 | +3.9% | 53 |
| FY12E $1.85 (FY11's) (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| FY13E $1.97 (FY12's) (2013-02-13 to 2013-12-31) | 47 | +8.9% | +0.3% to +19.1% | 0 | 0 | +3.6% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| latest print Q4 2012 (2013-02-13 to 2013-04-12) | 9 | +8.9% | +5.0% to +19.1% | 0 | 0 | +5.8% | 9 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +3.2% | +0.3% to +8.4% | 0 | 0 | +0.8% | 13 |
| latest print Q2 2013 (2013-07-17 to 2013-10-11) | 13 | +9.0% | +5.0% to +17.8% | 0 | 0 | +7.1% | 13 |
| latest print Q3 2013 (2013-10-16 to 2013-12-31) | 12 | +13.3% | +9.1% to +17.1% | 0 | 0 | +2.9% | 12 |

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +25.3% | +15.0% to +33.0% | 1 | 22 | +16.2% | 22 |
| FY10E $3.06 (FY09's) (2011-01-07 to 2011-02-04) | 5 | +25.3% | +23.4% to +26.4% | 0 | 5 | +18.6% | 5 |
| FY11E $5.06 (FY10's) (2011-02-10 to 2011-12-30) | 47 | +25.1% | +15.0% to +33.0% | 1 | 17 | +15.6% | 17 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +25.3% | +23.4% to +26.4% | 0 | 5 | +18.6% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-21) | 11 | +26.6% | +22.0% to +31.6% | 0 | 11 | +16.2% | 11 |
| latest print Q1 2011 (2011-04-27 to 2011-07-15) | 12 | +30.2% | +24.0% to +33.0% | 1 | 6 | +15.5% | 6 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +18.8% | +15.0% to +26.8% | 0 | 0 | +15.3% | 0 |
| latest print Q3 2011 (2011-10-19 to 2011-12-30) | 11 | +23.2% | +21.0% to +31.2% | 0 | 0 | +16.7% | 0 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-02-08 to 2012-02-17) | 2 | +19.0% | +17.3% to +19.0% | 0 | 0 | +16.6% | 0 |
| class FAIR, legacy tier AVOID (2012-02-24 to 2012-03-09) | 3 | +16.6% | +14.9% to +17.1% | 0 | 0 | +15.2% | 0 |
| class RICH, legacy tier AVOID (2012-03-16 to 2012-12-28) | 42 | +15.4% | +2.8% to +25.9% | 0 | 0 | +5.4% | 42 |
| FY11E $5.06 (FY10's) (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| FY12E $3.69 (FY11's) (2012-02-08 to 2012-08-10) | 27 | +13.8% | +2.8% to +19.0% | 0 | 0 | +5.4% | 22 |
| FY12E $1.845 (FY11's) (2012-08-17 to 2012-08-17) | 1 | +9.1% | +9.1% to +9.1% | 0 | 0 | +0.2% | 1 |
| FY12E $1.85 (FY11's) (2012-08-24 to 2012-12-28) | 19 | +19.1% | +12.7% to +25.9% | 0 | 0 | +7.0% | 19 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| latest print Q4 2011 (2012-02-08 to 2012-04-13) | 10 | +15.1% | +10.0% to +19.0% | 0 | 0 | +14.6% | 5 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +13.8% | +11.2% to +17.9% | 0 | 0 | +3.8% | 13 |
| latest print Q2 2012 (2012-07-18 to 2012-10-12) | 13 | +15.4% | +2.8% to +22.3% | 0 | 0 | +3.9% | 13 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +21.6% | +14.8% to +25.9% | 0 | 0 | +8.9% | 11 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +9.7% | +0.3% to +23.2% | 0 | 0 | +3.9% | 53 |
| FY12E $1.85 (FY11's) (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| FY13E $1.97 (FY12's) (2013-02-13 to 2013-12-31) | 47 | +8.9% | +0.3% to +19.1% | 0 | 0 | +3.6% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| latest print Q4 2012 (2013-02-13 to 2013-04-12) | 9 | +8.9% | +5.0% to +19.1% | 0 | 0 | +5.8% | 9 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +3.2% | +0.3% to +8.4% | 0 | 0 | +0.8% | 13 |
| latest print Q2 2013 (2013-07-17 to 2013-10-11) | 13 | +9.0% | +5.0% to +17.8% | 0 | 0 | +7.1% | 13 |
| latest print Q3 2013 (2013-10-16 to 2013-12-31) | 12 | +13.3% | +9.1% to +17.1% | 0 | 0 | +2.9% | 12 |

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-02-08 to 2012-02-17) | 2 | +19.0% | +17.3% to +19.0% | 0 | 0 | +16.6% | 0 |
| class FAIR, legacy tier AVOID (2012-02-24 to 2012-03-09) | 3 | +16.6% | +14.9% to +17.1% | 0 | 0 | +15.2% | 0 |
| class RICH, legacy tier AVOID (2012-03-16 to 2012-12-28) | 42 | +15.4% | +2.8% to +25.9% | 0 | 0 | +5.4% | 42 |
| FY11E $5.06 (FY10's) (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| FY12E $3.69 (FY11's) (2012-02-08 to 2012-08-10) | 27 | +13.8% | +2.8% to +19.0% | 0 | 0 | +5.4% | 22 |
| FY12E $1.845 (FY11's) (2012-08-17 to 2012-08-17) | 1 | +9.1% | +9.1% to +9.1% | 0 | 0 | +0.2% | 1 |
| FY12E $1.85 (FY11's) (2012-08-24 to 2012-12-28) | 19 | +19.1% | +12.7% to +25.9% | 0 | 0 | +7.0% | 19 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +21.7% | +15.6% to +24.4% | 0 | 0 | +17.1% | 0 |
| latest print Q4 2011 (2012-02-08 to 2012-04-13) | 10 | +15.1% | +10.0% to +19.0% | 0 | 0 | +14.6% | 5 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +13.8% | +11.2% to +17.9% | 0 | 0 | +3.8% | 13 |
| latest print Q2 2012 (2012-07-18 to 2012-10-12) | 13 | +15.4% | +2.8% to +22.3% | 0 | 0 | +3.9% | 13 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +21.6% | +14.8% to +25.9% | 0 | 0 | +8.9% | 11 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +9.7% | +0.3% to +23.2% | 0 | 0 | +3.9% | 53 |
| FY12E $1.85 (FY11's) (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| FY13E $1.97 (FY12's) (2013-02-13 to 2013-12-31) | 47 | +8.9% | +0.3% to +19.1% | 0 | 0 | +3.6% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| latest print Q4 2012 (2013-02-13 to 2013-04-12) | 9 | +8.9% | +5.0% to +19.1% | 0 | 0 | +5.8% | 9 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +3.2% | +0.3% to +8.4% | 0 | 0 | +0.8% | 13 |
| latest print Q2 2013 (2013-07-17 to 2013-10-11) | 13 | +9.0% | +5.0% to +17.8% | 0 | 0 | +7.1% | 13 |
| latest print Q3 2013 (2013-10-16 to 2013-12-31) | 12 | +13.3% | +9.1% to +17.1% | 0 | 0 | +2.9% | 12 |

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +9.7% | +0.3% to +23.2% | 0 | 0 | +3.9% | 53 |
| FY12E $1.85 (FY11's) (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| FY13E $1.97 (FY12's) (2013-02-13 to 2013-12-31) | 47 | +8.9% | +0.3% to +19.1% | 0 | 0 | +3.6% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +19.0% | +12.9% to +23.2% | 0 | 0 | +9.5% | 6 |
| latest print Q4 2012 (2013-02-13 to 2013-04-12) | 9 | +8.9% | +5.0% to +19.1% | 0 | 0 | +5.8% | 9 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +3.2% | +0.3% to +8.4% | 0 | 0 | +0.8% | 13 |
| latest print Q2 2013 (2013-07-17 to 2013-10-11) | 13 | +9.0% | +5.0% to +17.8% | 0 | 0 | +7.1% | 13 |
| latest print Q3 2013 (2013-10-16 to 2013-12-31) | 12 | +13.3% | +9.1% to +17.1% | 0 | 0 | +2.9% | 12 |

## Reading it (hypotheses)

- **CHEAP was two different calls.** The 57 dates to 2011-02-04, on FY08's and FY09's earnings, returned a median +36.4%: 37 cleared the hurdle and 55 beat SPY.
  The 52 dates from 2011-02-10, on FY10's GAAP $5.06, returned +24.6%: 1 cleared the hurdle and 17 beat SPY, the last on 2011-06-03. A P/E of 12-14x
  that rests on a transaction gain was a weak reason to call the stock cheap. The method's rule let the gain in, as reported.
- **The scenarios of 2011 were out of reach.** BASE carried the acquired bottler's +38% to +45% growth forward ($188-211 a share against $63-71), so all 52 of those dates landed nearest
  BEAR although the stock rose. The class was not affected (0 classes in the sensitivity); a reader of the price targets would have been.
- **RICH was right, partly for a mechanical reason.** BEAR from February 2012 is FY11's fall from the gain year (-27%/yr). On the company's own figures 27 dates
  from 2012-02-08 to 2013-02-13 would have been CHEAP (15) or FAIR (12) instead; all of them lagged SPY, so in this sample the harsher reading scored better. One period,
  not evidence for the rule.
- **The distance to the EPP floor** ranks the returns across the range (rank correlation -0.71 with the 2-year return, -0.49 with the excess over SPY), but within CHEAP it
  does not (+0.17 and +0.36): the 2011 floor of $81-86 was itself built on the gain.
- **Entry points.** The best dates were April to October 2010, at 16-20x and with the pending acquisition holding buybacks back: +34% to +65% over two years, all 26 beating SPY.
