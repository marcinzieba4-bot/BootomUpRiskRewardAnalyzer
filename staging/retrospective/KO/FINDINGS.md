# KO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 KO weekly dates from 2008-01-04 to 2009-12-31, all The Coca-Cola Company (NYSE: KO); 2010-2013, 2014-2017, 2018-2021 and 2022-2026 have their own parts below, and the last part looks across all years.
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

# 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Scored only after the range's build, validation outputs, README section and firewall result were committed and pushed (`443af12d7`), on 2026-12-23. The dates
overlap heavily: 208 rows are about two independent two-year periods. SPY rose through most of it.

## Overall

- **RICH on every date, and KO did miss the hurdle.** The median 2-year total return is +16.1% (range -1.6% to +32.4%); 1 of 208 dates cleared the 15%/yr hurdle (2016-12-02, +32.4%), and 9 lost money.
- **It lagged SPY less reliably than in 2012-2013.** 60 of 208 dates beat SPY over two years (28 from January to August 2014, 2 in June 2015, 30 from November 2016 on). The call, which needs both the
  missed hurdle and the lag, held on 147 dates. The median excess is -5.1 points.
- As in 2012-2013, RICH meant a slow holding, not a falling one: the worst drawdown within two years is -15.3%.
- Over three years 3 dates cleared the hurdle and 9 beat SPY, all from 2017.
- The price two years later stood nearest BULL on 193 dates, XBULL on 13 and BASE on 2, never BEAR.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +14.7% | -1.6% to +29.4% | 0 | 28 | +4.0% | 22 |
| FY13E $1.97 (FY12's) (2014-01-10 to 2014-02-14) | 6 | +17.3% | +9.8% to +20.2% | 0 | 6 | +6.0% | 0 |
| FY14E $1.90 (FY13's) (2014-02-19 to 2014-12-26) | 45 | +14.2% | -1.6% to +29.4% | 0 | 22 | +3.8% | 22 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +17.3% | +9.8% to +20.2% | 0 | 6 | +6.0% | 0 |
| latest print Q4 2013 (2014-02-19 to 2014-04-11) | 8 | +25.4% | +19.6% to +29.4% | 0 | 8 | +8.2% | 0 |
| latest print Q1 2014 (2014-04-16 to 2014-07-18) | 14 | +15.8% | +10.0% to +19.9% | 0 | 12 | +3.2% | 1 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +10.6% | -0.1% to +18.7% | 0 | 2 | +4.1% | 11 |
| latest print Q3 2014 (2014-10-22 to 2014-12-26) | 10 | +5.8% | -1.6% to +10.3% | 0 | 0 | +3.4% | 10 |

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +13.9% | +1.9% to +28.5% | 0 | 2 | +4.5% | 51 |
| FY14E $1.90 (FY13's) (2015-01-02 to 2015-02-06) | 6 | +4.8% | +1.9% to +7.1% | 0 | 0 | +3.3% | 6 |
| FY15E $1.60 (FY14's) (2015-02-11 to 2015-12-31) | 47 | +14.8% | +2.2% to +28.5% | 0 | 2 | +4.5% | 45 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +4.8% | +1.9% to +7.1% | 0 | 0 | +3.3% | 6 |
| latest print Q4 2014 (2015-02-11 to 2015-04-17) | 10 | +11.1% | +2.2% to +13.7% | 0 | 0 | +5.9% | 10 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +16.8% | +11.9% to +21.6% | 0 | 2 | +4.8% | 11 |
| latest print Q2 2015 (2015-07-23 to 2015-10-16) | 13 | +18.8% | +14.8% to +28.5% | 0 | 0 | +7.1% | 13 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +13.8% | +11.3% to +19.8% | 0 | 0 | +3.2% | 11 |

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +12.2% | -1.0% to +32.4% | 1 | 7 | +3.5% | 45 |
| FY15E $1.60 (FY14's) (2016-01-08 to 2016-02-05) | 5 | +17.8% | +12.6% to +19.5% | 0 | 0 | +6.1% | 5 |
| FY16E $1.67 (FY15's) (2016-02-10 to 2016-12-30) | 47 | +8.9% | -1.0% to +32.4% | 1 | 7 | +2.8% | 40 |
| latest print Q3 2015 (2016-01-08 to 2016-02-05) | 5 | +17.8% | +12.6% to +19.5% | 0 | 0 | +6.1% | 5 |
| latest print Q4 2015 (2016-02-10 to 2016-04-15) | 10 | +4.8% | -1.0% to +9.3% | 0 | 0 | -0.3% | 10 |
| latest print Q1 2016 (2016-04-21 to 2016-07-22) | 14 | +3.8% | -0.6% to +6.9% | 0 | 0 | -0.0% | 14 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +14.4% | +8.9% to +17.1% | 0 | 0 | +5.1% | 13 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +25.3% | +16.1% to +32.4% | 1 | 7 | +9.1% | 3 |

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +22.2% | +13.2% to +29.5% | 0 | 23 | +7.8% | 29 |
| FY16E $1.67 (FY15's) (2017-01-06 to 2017-02-03) | 5 | +22.6% | +21.3% to +24.6% | 0 | 5 | +9.6% | 0 |
| FY17E $1.49 (FY16's) (2017-02-10 to 2017-12-29) | 47 | +22.1% | +13.2% to +29.5% | 0 | 18 | +7.4% | 29 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +22.6% | +21.3% to +24.6% | 0 | 5 | +9.6% | 0 |
| latest print Q4 2016 (2017-02-10 to 2017-04-21) | 11 | +16.3% | +13.2% to +29.5% | 0 | 1 | +8.1% | 10 |
| latest print Q1 2017 (2017-04-26 to 2017-07-21) | 13 | +20.1% | +13.8% to +24.4% | 0 | 0 | +5.8% | 13 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +24.9% | +21.8% to +27.6% | 0 | 10 | +6.3% | 3 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +24.1% | +18.9% to +27.5% | 0 | 7 | +9.6% | 3 |

## Reading it (hypotheses)

- **The class could not separate dates.** All 208 share one class and one tier. The dates that beat SPY fall in runs at the start and the end of the range, so what separated them was the two years SPY had, not
  a signal of the model.
- **The gap to the EPP floor said nothing about the absolute return across the range** (rank correlation +0.05; -0.93 in 2008-2009) and a little about the excess (-0.36). Within single years it ranks better for the
  return (-0.83 in 2014, -0.88 in 2016, but -0.15 in 2015 and -0.32 in 2017), as the price moves against a fixed EPS.
- **BASE and BEAR were too low as price targets.** BEAR never landed and BASE landed twice. BEAR repeats the fall from FY2010's gain every year, and in 2017 BASE carries the sale of bottlers forward as if it were falling demand.
  Growth without refranchising is a hypothesis to test on other franchisors, not a change to the archive; here it moved no class.
- **What the RICH label was worth:** for a holder who needed 15% a year, staying out was right on 207 of 208 dates. For one who only wanted to match the index, it was wrong on 60.

# 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Scored only after the range's build, validation outputs, README section and firewall result were committed and pushed (`debfa6acd`), on 2026-12-23. The dates
overlap heavily: 209 rows are about two independent two-year periods, and the crash of March 2020 lies inside the two years of every date from March 2018 to March 2020.

## Overall

- **RICH was right on the hurdle and only half right against SPY.** Of 187 RICH dates 161 missed the 15%/yr hurdle, but 96 beat SPY; the call, which needs both the miss and the lag, held on 89. Median 2-year total
  return +16.3%.
- **The 20 CHEAP calls held on 19 dates, for two different reasons.** The 6 of March and April 2020 returned a median +51.1% and 5 cleared the hurdle, yet none beat SPY. The 14 of July to October 2021 returned a median
  +13.0%, none cleared the hurdle, and all beat a weak SPY.
- All 209 dates: median +16.2% (range -3.8% to +65.7%, one of them a loss), 31 cleared the hurdle, 110 beat SPY, median excess +2.9 points.
- Over three years 6 dates cleared the hurdle, all from 2020, and 23 beat SPY.
- The price two years later stood nearest BULL on 100 dates, XBULL on 73, BASE on 33 and BEAR on 3. The worst drawdown within two years is -37.5%.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +14.1% | -3.8% to +44.6% | 4 | 23 | +12.7% | 29 |
| FY17E $1.49 (FY16's) (2018-01-05 to 2018-02-09) | 6 | +27.4% | +25.4% to +44.6% | 1 | 6 | +10.5% | 0 |
| FY18E $1.49 (FY16's) (2018-02-16 to 2018-12-28) | 46 | +13.8% | -3.8% to +43.7% | 3 | 17 | +14.1% | 29 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +27.4% | +25.4% to +44.6% | 1 | 6 | +10.5% | 0 |
| latest print Q4 2017 (2018-02-16 to 2018-04-20) | 10 | +13.6% | -3.8% to +43.7% | 3 | 10 | +20.1% | 0 |
| latest print Q1 2018 (2018-04-25 to 2018-07-20) | 13 | +13.7% | +8.3% to +20.7% | 0 | 7 | +20.3% | 6 |
| latest print Q2 2018 (2018-07-26 to 2018-10-26) | 14 | +14.1% | +6.2% to +21.6% | 0 | 0 | +10.2% | 14 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +14.0% | +7.1% to +21.6% | 0 | 0 | +1.9% | 9 |

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +12.2% | +3.2% to +22.4% | 0 | 0 | +0.4% | 52 |
| FY18E $1.49 (FY16's) (2019-01-04 to 2019-02-08) | 6 | +9.8% | +6.2% to +17.7% | 0 | 0 | +4.6% | 6 |
| FY19E $1.57 (FY18's) (2019-02-15 to 2019-06-21) | 19 | +19.2% | +11.8% to +22.4% | 0 | 0 | +3.9% | 19 |
| FY19E $1.50 (FY18's) (2019-06-28 to 2019-12-27) | 27 | +10.7% | +3.2% to +15.0% | 0 | 0 | -1.7% | 27 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +9.8% | +6.2% to +17.7% | 0 | 0 | +4.6% | 6 |
| latest print Q4 2018 (2019-02-15 to 2019-04-18) | 10 | +19.9% | +17.1% to +22.4% | 0 | 0 | +7.3% | 10 |
| latest print Q1 2019 (2019-04-24 to 2019-07-19) | 13 | +15.2% | +10.3% to +20.7% | 0 | 0 | +0.4% | 13 |
| latest print Q2 2019 (2019-07-24 to 2019-10-11) | 12 | +8.7% | +3.2% to +15.0% | 0 | 0 | -2.4% | 12 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +10.7% | +4.5% to +14.2% | 0 | 0 | -0.8% | 11 |

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 43 | +26.4% | +6.8% to +51.0% | 18 | 33 | +20.0% | 8 |
| class FAIR, legacy tier WATCHLIST (2020-02-28 to 2020-03-06) | 2 | +22.6% | +19.2% to +22.6% | 0 | 0 | +4.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-13 to 2020-04-17) | 3 | +37.1% | +25.5% to +42.3% | 2 | 0 | +16.1% | 2 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-04-03) | 3 | +51.6% | +51.1% to +65.7% | 3 | 0 | +32.0% | 3 |
| class RICH, legacy tier WATCHLIST (2020-05-15 to 2020-06-26) | 2 | +59.7% | +52.4% to +59.7% | 2 | 2 | +34.8% | 0 |
| FY19E $1.50 (FY18's) (2020-01-03 to 2020-01-24) | 4 | +14.5% | +9.7% to +14.8% | 0 | 0 | -2.2% | 4 |
| FY20E $2.07 (FY19's) (2020-01-31 to 2020-12-31) | 49 | +33.4% | +6.8% to +65.7% | 25 | 35 | +21.1% | 9 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +14.5% | +9.7% to +14.8% | 0 | 0 | -2.2% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-17) | 12 | +25.5% | +6.8% to +65.7% | 5 | 0 | +15.9% | 9 |
| latest print Q1 2020 (2020-04-22 to 2020-07-17) | 13 | +47.3% | +35.1% to +59.7% | 13 | 11 | +27.3% | 0 |
| latest print Q2 2020 (2020-07-22 to 2020-10-16) | 13 | +28.7% | +14.0% to +45.0% | 6 | 13 | +22.3% | 0 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +24.8% | +17.5% to +33.5% | 1 | 11 | +15.3% | 0 |

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 38 | +21.4% | +4.9% to +33.2% | 2 | 38 | +13.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-07-22 to 2021-09-03) | 7 | +13.8% | +10.8% to +16.8% | 0 | 7 | +7.7% | 7 |
| class CHEAP, legacy tier BUY (2021-09-10 to 2021-10-22) | 7 | +11.2% | +3.6% to +13.5% | 0 | 7 | +11.7% | 7 |
| FY20E $2.07 (FY19's) (2021-01-08 to 2021-02-05) | 5 | +31.0% | +27.4% to +33.2% | 2 | 5 | +26.8% | 0 |
| FY21E $1.79 (FY20's) (2021-02-11 to 2021-12-31) | 47 | +15.3% | +3.6% to +29.2% | 0 | 47 | +12.2% | 14 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | +31.0% | +27.4% to +33.2% | 2 | 5 | +26.8% | 0 |
| latest print Q4 2020 (2021-02-11 to 2021-04-16) | 10 | +24.8% | +21.4% to +29.2% | 0 | 10 | +21.3% | 0 |
| latest print Q1 2021 (2021-04-20 to 2021-07-16) | 13 | +19.1% | +13.9% to +25.3% | 0 | 13 | +12.6% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-22) | 14 | +13.0% | +3.6% to +16.8% | 0 | 14 | +9.5% | 14 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | +7.7% | +4.9% to +16.2% | 0 | 10 | +6.9% | 0 |

## Reading it (hypotheses)

- **The best entries were missed or labelled RICH.** The 13 dates on the Q1 2020 release (2020-04-22 to 07-17) all cleared the hurdle, at a median +47.3%, and all are RICH: one quarter's +1% growth had replaced the +18% before it. The
  label moved with the growth input, not with the price.
- **The CHEAP dates of 2021 were no better than the RICH ones around them.** Their median (+13.0%) lies between the RICH dates just before (+19.1%) and just after (+7.7%). Their one input, +37% against the quarter of the lockdowns, was an
  artefact; that the call "held" is SPY's weakness.
- **The gap to the EPP floor ranked the dates better than the class did:** rank correlation with the 2-year return -0.65 across the range (-0.16 in 2018, -0.78, -0.88 and -0.76 in 2019-2021), after +0.05 in 2014-2017 and -0.93 in 2008-2009.
  It uses no growth input.
- **A hypothesis for the live model, not a change to the archive:** when the latest quarter laps a shock or an acquisition, read the EPP gap and the P/E percentile before the class, and distrust a CHEAP or RICH that one quarter's growth decides.

# 2022-2026 (259 dates, 2022-01-07 to 2026-12-18)

Scored only after the range's build, validation outputs, README section and firewall result were committed and pushed (`e4b850e67`), on 2026-12-23. 155 dates (to 2024-12-20) have a full two years, 102 have three; the 104 dates
from 2024-12-27 have none yet. The scored dates are about one and a half independent two-year periods, all of them in a strong market for SPY.

## Overall

- **Few dates kept up with SPY, whatever the label.** All 155: median 2-year total return +23.9% (range -4.8% to +67.4%, three of them a loss), 37 cleared the 15%/yr hurdle, 20 beat SPY, median excess -20.3 points.
- **RICH held on 64 of 89 dates** (median +25.5%, 24 cleared the hurdle, 12 beat SPY). The misses are all of 2024 but one.
- **CHEAP held on 15 of 34** (median +30.2%, 13 cleared the hurdle, 8 beat SPY): 3 of 16 in 2022, 2 of 7 in 2023, 10 of 11 in 2024.
- **FAIR held on none of 32:** the stock lagged SPY by a median 29 points, so the call was too kind every time.
- Over three years 19 of 102 dates cleared the hurdle, all from 2023, and 7 beat SPY.
- The price two years later stood nearest BASE on 124 dates, BULL on 19, XBULL on 12 and BEAR on none. The worst drawdown within two years is -20.9%.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-04-22) | 13 | +3.1% | -4.8% to +5.2% | 0 | 1 | -4.5% | 12 |
| class RICH, legacy tier WATCHLIST (2022-02-11 to 2022-03-18) | 3 | +6.1% | +4.8% to +10.2% | 0 | 0 | -0.5% | 3 |
| class FAIR, legacy tier WATCHLIST (2022-04-26 to 2022-12-30) | 12 | +4.8% | +0.5% to +18.1% | 0 | 0 | -5.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-05-20 to 2022-11-04) | 11 | +9.5% | +5.6% to +28.8% | 0 | 0 | -2.8% | 0 |
| class CHEAP, legacy tier WATCHLIST (2022-07-01 to 2022-07-01) | 1 | +4.0% | +4.0% to +4.0% | 0 | 0 | -7.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-09-02 to 2022-12-16) | 8 | +9.4% | +5.1% to +27.4% | 0 | 0 | +1.7% | 0 |
| class CHEAP, legacy tier BUY (2022-09-30 to 2022-10-21) | 4 | +34.7% | +30.8% to +34.9% | 3 | 0 | +13.7% | 3 |
| FY21E $1.79 (FY20's) (2022-01-07 to 2022-02-04) | 5 | +4.9% | +3.5% to +5.2% | 0 | 1 | -1.8% | 4 |
| FY22E $2.25 (FY21's) (2022-02-11 to 2022-12-30) | 47 | +7.3% | -4.8% to +34.9% | 3 | 0 | -2.8% | 14 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | +4.9% | +3.5% to +5.2% | 0 | 1 | -1.8% | 4 |
| latest print Q4 2021 (2022-02-11 to 2022-04-22) | 11 | +2.3% | -4.8% to +10.2% | 0 | 0 | -4.5% | 11 |
| latest print Q1 2022 (2022-04-26 to 2022-07-22) | 13 | +5.7% | +0.5% to +11.6% | 0 | 0 | -5.4% | 0 |
| latest print Q2 2022 (2022-07-27 to 2022-10-21) | 13 | +24.5% | +11.5% to +34.9% | 3 | 0 | -0.6% | 3 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +7.3% | +3.5% to +19.0% | 0 | 0 | +1.7% | 0 |

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2023-01-06 to 2023-11-10) | 11 | +25.0% | +1.9% to +31.3% | 0 | 0 | +9.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-20 to 2023-10-20) | 5 | +12.2% | +10.7% to +32.6% | 1 | 0 | +7.3% | 1 |
| class FAIR, legacy tier WATCHLIST (2023-03-24 to 2023-03-24) | 1 | +19.5% | +19.5% to +19.5% | 0 | 0 | +7.4% | 0 |
| class RICH, legacy tier WATCHLIST (2023-03-31 to 2023-12-29) | 27 | +22.0% | +17.4% to +30.6% | 0 | 0 | +12.6% | 27 |
| class RICH, legacy tier AVOID (2023-04-25 to 2023-07-27) | 5 | +18.0% | +14.4% to +20.6% | 0 | 0 | +4.3% | 5 |
| class CHEAP, legacy tier BUY (2023-10-06 to 2023-10-13) | 2 | +33.7% | +31.8% to +33.7% | 1 | 0 | +28.4% | 1 |
| class RICH, legacy tier ACCUMULATE (2023-11-17 to 2023-11-17) | 1 | +30.3% | +30.3% to +30.3% | 0 | 0 | +19.2% | 1 |
| FY22E $2.25 (FY21's) (2023-01-06 to 2023-02-10) | 6 | +11.8% | +1.9% to +14.6% | 0 | 0 | +6.7% | 0 |
| FY23E $2.19 (FY22's) (2023-02-15 to 2023-12-29) | 46 | +23.2% | +14.4% to +33.7% | 2 | 0 | +12.3% | 35 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +11.8% | +1.9% to +14.6% | 0 | 0 | +6.7% | 0 |
| latest print Q4 2022 (2023-02-15 to 2023-04-21) | 10 | +21.9% | +17.4% to +28.0% | 0 | 0 | +8.0% | 4 |
| latest print Q1 2023 (2023-04-25 to 2023-07-21) | 13 | +20.6% | +14.4% to +25.5% | 0 | 0 | +10.2% | 13 |
| latest print Q2 2023 (2023-07-27 to 2023-10-20) | 13 | +22.0% | +17.0% to +33.7% | 2 | 0 | +17.2% | 11 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | +29.5% | +25.8% to +31.3% | 0 | 0 | +18.3% | 7 |

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2024-01-05 to 2024-12-20) | 23 | +32.7% | +20.5% to +67.4% | 15 | 9 | +16.0% | 8 |
| class CHEAP, legacy tier BUY (2024-02-14 to 2024-04-26) | 11 | +35.9% | +30.2% to +43.7% | 8 | 8 | +18.7% | 10 |
| class RICH, legacy tier ACCUMULATE (2024-05-01 to 2024-07-12) | 11 | +34.6% | +30.3% to +38.3% | 8 | 1 | +15.0% | 3 |
| class RICH, legacy tier AVOID (2024-08-30 to 2024-10-24) | 6 | +29.3% | +28.0% to +43.9% | 1 | 1 | +7.7% | 5 |
| FY23E $2.19 (FY22's) (2024-01-05 to 2024-02-09) | 6 | +28.9% | +20.5% to +37.6% | 1 | 0 | +16.2% | 5 |
| FY24E $2.47 (FY23's) (2024-02-14 to 2024-12-20) | 45 | +35.7% | +27.9% to +67.4% | 31 | 19 | +15.8% | 21 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +28.9% | +20.5% to +37.6% | 1 | 0 | +16.2% | 5 |
| latest print Q4 2023 (2024-02-14 to 2024-04-26) | 11 | +35.9% | +30.2% to +43.7% | 8 | 8 | +18.7% | 10 |
| latest print Q1 2024 (2024-05-01 to 2024-07-19) | 12 | +34.6% | +30.3% to +38.3% | 8 | 1 | +15.0% | 4 |
| latest print Q2 2024 (2024-07-24 to 2024-10-18) | 13 | +31.2% | +27.9% to +39.1% | 6 | 1 | +8.2% | 7 |
| latest print Q3 2024 (2024-10-24 to 2024-12-20) | 9 | +56.1% | +43.9% to +67.4% | 9 | 9 | +27.6% | 0 |

2025 and 2026 have no two-year outcome yet. The 52 dates from 2024-12-27 to 2025-12-19, all RICH, have one year: a median +20.6%, and 31 beat SPY, against the label so far.

## Reading it (hypotheses)

- **The gap to the EPP floor ranked the dates best again:** rank correlation with the 2-year return -0.79 across the scored dates (-0.67, -0.61 and -0.43 inside 2022, 2023 and 2024), next to -0.75 for the P/E percentile and -0.05 for the adjusted gap
  that makes the class. The 33 dates less than 13% above the floor returned a median +36.1%, 26 cleared the hurdle and 16 beat SPY; the 101 dates 20% or more above it returned +18.1%, 6 and 2.
- **Growth carried forward made 2022's CHEAP dates.** Twelve of the 13 that failed were bought at 26-29 times GAAP earnings, on +18% to +20% for one quarter; the ones near the floor (October 2022, October 2023, early 2024) did well.
- **The RICH dates of late 2024 are the largest miss:** the nine on the Q3 2024 release returned +43.9% to +67.4%, at 25-27 times earnings and 9% to 18% above the floor. One quarter at +4% excluding currency had set BASE.
- **A hypothesis for the live model, not a change to the archive:** for a steady franchise, let the distance to the EPP floor and the P/E percentile lead, and treat the class as a comment on the latest quarter.

# KO across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py KO` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored
dates on which that label would have been right: a label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about nine
separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 268 | 211 (79%) | 44% | +28.4% | +4.8 | 66% |
| FAIR | 39 | 0 (0%) | 51% | +16.6% | -28.7 | 0% |
| RICH | 579 | 395 (68%) | 55% | +16.3% | -10.0 | 29% |
| All | 886 | 606 (68%) |  | +18.6% | -6.4 | 39% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 41.50-63.77 | 52/0/0 | +3.6% | +13.8 | 12 | 52 of 52 |
| 2009 | 39.10-59.11 | 53/0/0 | +45.8% | +3.2 | 41 | 53 of 53 |
| 2010 | 50.05-65.77 | 52/0/0 | +37.0% | +9.4 | 37 | 50 of 52 |
| 2011 | 62.21-71.23 | 52/0/0 | +25.2% | -2.8 | 1 | 22 of 52 |
| 2012 | 35.97-80.83 | 5/5/42 | +16.4% | -27.9 | 0 | 42 of 52 |
| 2013 | 36.91-42.97 | 0/0/53 | +9.7% | -21.8 | 0 | 53 of 53 |
| 2014 | 37.10-44.83 | 0/0/51 | +14.7% | +1.2 | 0 | 22 of 51 |
| 2015 | 38.13-43.54 | 0/0/53 | +13.9% | -7.6 | 0 | 51 of 53 |
| 2016 | 40.36-46.87 | 0/0/52 | +11.8% | -29.1 | 1 | 45 of 52 |
| 2017 | 40.58-46.54 | 0/0/52 | +22.1% | -1.5 | 0 | 29 of 52 |
| 2018 | 42.14-50.40 | 0/0/52 | +14.1% | -3.8 | 4 | 29 of 52 |
| 2019 | 44.84-55.35 | 0/0/52 | +12.2% | -37.7 | 0 | 52 of 52 |
| 2020 | 38.30-60.13 | 6/2/45 | +27.3% | +7.1 | 25 | 13 of 53 |
| 2021 | 48.15-59.21 | 14/0/38 | +15.9% | +12.6 | 2 | 14 of 52 |
| 2022 | 54.51-65.72 | 16/20/16 | +5.9% | -26.8 | 3 | 18 of 52 |
| 2023 | 52.89-64.11 | 7/12/33 | +21.9% | -24.1 | 2 | 35 of 52 |
| 2024 | 58.28-72.47 | 11/0/40 | +33.4% | -4.4 | 32 | 26 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 241 | +30.3% | +5.4 | 71% |
| tier ACCUMULATE | 57 | +21.2% | -27.9 | 14% |
| tier WATCHLIST | 73 | +22.6% | -19.4 | 15% |
| tier AVOID | 515 | +15.0% | -9.2 | 30% |
| price below the EPP floor | 140 | +36.8% | +3.2 | 59% |
| price above the EPP floor | 746 | +16.4% | -8.3 | 35% |
| CHEAP on the highest EPS of the history | 193 | +27.0% | +3.2 | 59% |
| CHEAP on a lower EPS | 75 | +33.7% | +8.4 | 85% |
| label holds in every robustness variant | 648 | +17.9% | -3.1 | 44% |
| label changes in some variant | 238 | +19.9% | -21.8 | 25% |

- **The labels added something at both ends.** CHEAP was right on 79% of its dates against 44% for calling every date CHEAP, RICH on 68% against 55%. FAIR was right on none of 39. But the CHEAP edge is mostly 2008-2010 (155 of its 211 right calls),
  one cycle that began with a crisis: from 2020 on CHEAP held on 34 of 54.
- **KO was a poor holding against the index for most of the period:** 39% of dates beat SPY, none in 2012, 2013, 2019 and 2023, one in 2022 and two in 2015. A patient buyer earned a median +18.6% over two years, 18% of dates cleared 15%/yr.
- **The P/E percentile (Spearman -0.57) and the gap to the EPP floor (-0.49) ranked the returns best,** the percentile right inside 16 of 17 years and the gap inside all 17. Ratio B (-0.40) and the adjusted gap (+0.26) have the right sign, each inside 13
  years. The proxy composite (-0.09) has the wrong sign, and inside 12 years: KO's quarterly signals did not help. Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic.
- **Below the EPP floor** 82 of 140 dates beat SPY and the median return was +36.8%; above it 263 of 746 and +16.4%. The floor was reached in 2008-2012 and on one date of March 2020, never since.
- **BUY is the tier that worked** (71% beat SPY, median +30.3%). ACCUMULATE (14%) and WATCHLIST (15%) did worse than AVOID (30%), so the middle tiers do not rank.
- **CHEAP did better off the peak:** 85% of 75 dates beat SPY when the EPS in use was below the highest of the history, 59% of 193 when it was the highest.
- **Labels that change in some robustness variant** beat SPY on 25% of dates, stable ones on 44%.
- **Not scored yet:** 52 RICH dates from late December 2024 returned a median +20.6% in one year, and 31 beat SPY.
- **On the last date, 2026-12-18,** the models read RICH and AVOID at $93.38: the 93rd percentile of KO's own P/E range and 46% above the EPP floor of $63.84. That is far from where KO's good entries were (within about 13% of the floor), though the last year's
  RICH calls were early.
- **Hypotheses, to test elsewhere and never to fold into KO's method:** (1) for a slow, steady franchise the price against its own range says more than the latest quarter; (2) a growth rate taken from one quarter should be read against the quarter it laps.
