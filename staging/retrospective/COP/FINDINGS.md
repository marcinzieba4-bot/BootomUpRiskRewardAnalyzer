# COP 2008-2026: findings (HINDSIGHT)

*2008-2009 first, then 2010-2013, 2014-2017 and 2018-2021; 2022-2026 is the last section.*

**Everything here uses prices from after the as-of dates.** These are labels and hypotheses. They are never inputs to a fact sheet, a
builder, a threshold or another ticker's models, and nothing in the COP build was changed after they were computed (2026-12-23). Tables:
`retro/generators/cop/findings_tables.py 2008,2009`; per date: `SERIES.md`. The 2012-05-01 distribution counts as value kept in the returns that
cross it (three-year horizons from May 2009 on).

103 of the 105 dates (2008-01-04 to 2009-12-31) were CHEAP and all 105 were BUY, so neither the class nor the tier separates anything.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 |
|---|---|---|---|---|---|---|
| all | 105 | +40.3% | -42.6% to +138.2% | 58 | 48 | +13.6% |
| 2008 | 52 | -27.5% | -42.6% to +46.4% | 6 | 0 | -38.4% |
| 2009 | 53 | +61.5% | +31.6% to +138.2% | 52 | 48 | +46.8% |
| Q3 2007 print (2008-01-04 to 2008-01-18) | 3 | -30.9% | -34.1% to -22.1% | 0 | 0 | -45.2% |
| Q4 2007 print (2008-01-24 to 2008-04-18) | 13 | -29.1% | -37.3% to -24.7% | 0 | 0 | -40.0% |
| Q1 2008 print (2008-04-25 to 2008-07-18) | 13 | -36.2% | -42.6% to -25.9% | 0 | 0 | -45.4% |
| Q2 2008 print (2008-07-24 to 2008-10-17) | 13 | -24.0% | -30.4% to +31.8% | 0 | 0 | -33.2% |
| Q3 2008 print (2008-10-23 to 2008-12-26) | 10 | +36.1% | +22.0% to +46.4% | 6 | 0 | +8.1% |
| Q3 2008 print (2009-01-02 to 2009-01-23) | 4 | +45.4% | +31.6% to +48.9% | 3 | 0 | +13.6% |
| Q4 2008 print (2009-01-29 to 2009-04-17) | 12 | +109.5% | +58.0% to +138.2% | 12 | 11 | +52.8% |
| Q1 2009 print (2009-04-24 to 2009-07-24) | 14 | +78.8% | +64.5% to +106.2% | 14 | 14 | +50.5% |
| Q2 2009 print (2009-07-30 to 2009-10-23) | 13 | +53.5% | +35.5% to +77.4% | 13 | 13 | +50.8% |
| Q3 2009 print (2009-10-29 to 2009-12-31) | 10 | +49.1% | +36.6% to +52.7% | 10 | 10 | +40.2% |

The call held (hurdle cleared or SPY beaten) on 58 of 105 dates. Over three years 58 cleared the hurdle and 70 beat SPY. The largest drawdown
within two years was -63.3% (2008-01-04), the smallest -18.2% (2009-02-20).

## By distance to the EPP floor on the as-of date

| Price against the floor | Dates | Cleared 15%/yr | Beat SPY | Median 2-yr return |
|---|---|---|---|---|
| above it | 42 | 1 | 0 | -30.0% |
| at or below it | 63 | 57 | 48 | +53.7% |

Prices were first below the floor on 2008-10-10. The two groups are almost the same as before and after the crash of autumn 2008: one episode, not
105 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **Cheap on record earnings is not a buy signal by itself for an oil company.** The 29 dates to 2008-07-18 were bought at 7.5-9.5x earnings
   near the stock's own median (39th-65th percentile), and none cleared the hurdle or beat SPY.
2. **The distance to the EPP floor carried the information the class did not.** One cycle of one stock can't set a threshold.
3. **The class was CHEAP through the bull scenarios.** BULL (+41.4%/yr from 1998's $0.44) and XBULL (+186.2%/yr) held Ratio B under 0.6 on every date,
   so the tier never moved.
4. **The adjusted anchor did not hurt in 2009.** The price was read on 2008's $10.66 while quarters earned $0.56 to $1.00; the recovery of 2010-2011
   made that look right. A slower recovery would have left the same CHEAP calls wrong.

---

# 2010-2013

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed and pushed. Nothing was changed after them. Tables:
`retro/generators/cop/findings_tables.py 2010,2011,2012,2013`. The Phillips 66 distribution counts as value kept in the returns that cross 2012-05-01.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +31.6% | -26.0% to +69.9% | 101 | 87 | +20.4% | 71 |
| 2010 | 52 | +43.9% | +18.6% to +68.5% | 42 | 52 | +30.2% | 3 |
| 2011 | 52 | +23.6% | +1.0% to +58.6% | 22 | 11 | +6.8% | 39 |
| 2012 | 52 | +39.7% | +17.9% to +69.9% | 36 | 24 | +28.6% | 28 |
| 2013 | 53 | +6.2% | -26.0% to +32.4% | 1 | 0 | +12.6% | 1 |
| CHEAP | 59 | +17.5% | -25.9% to +69.9% | 17 | 15 | +24.8% | 17 |
| FAIR | 31 | +28.5% | -26.0% to +58.6% | 15 | 7 | +17.4% | 18 |
| RICH | 119 | +35.8% | +1.0% to +68.5% | 69 | 65 | +20.0% | 36 |

**The class pointed the wrong way: RICH dates returned more than CHEAP ones.** Over three years 70 of 209 cleared the hurdle and 67 beat SPY.
The largest drawdown within two years was -51.4% (2013-08-30), the smallest -14.6%.

By stretch of the accounts:

| Dates | Class | Median 2-yr return | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|
| 2010-01-08 to 01-22 (3) | CHEAP on 2008's $10.66 | +45.4% | 3 | 3 |
| 2010-01-28 to 2011-01-21 (52) | RICH on 2009's $3.58 | +42.2% | 39 | 52 |
| 2011-01-27 to 2012-01-20 (52) | RICH 39, FAIR 13 | +27.5% | 25 | 8 |
| 2012-01-26 to 04-27 (14) | RICH 9, FAIR 5 | +28.5% | 4 | 2 |
| 2012-05-04 to 07-20 (12) | CHEAP, price without refining over EPS with it | +62.9% | 12 | 12 |
| 2012-07-26 to 11-30 (19) | RICH once 2011 is restated | +44.2% | 16 | 10 |
| 2012-12-07 to 2013-01-25 (8) | CHEAP once the window starts in 2009 | +24.5% | 1 | 0 |
| 2013-02-01 to 12-31 (49) | CHEAP 36, FAIR 13 | -5.8% | 1 | 0 |

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A trough year's EPS makes an oil company look dear just when it is not.** All 52 dates on 2009's $3.58 were RICH and all 52 beat SPY. With the 2008 calls (cheap on record
   earnings, then a loss) this is the same error twice, in both directions: the last full year's EPS is a poor anchor for a cyclical.
2. **A window that mixes prices with the spun-off business and EPS without it flatters what comes after.** 36 of 2013's 49 dates on $5.37 read CHEAP, one cleared the hurdle and none beat SPY.
   The encoding decided before outcomes stands; this is one stock before one oil-price fall, so it is no evidence for changing it.
3. **The 12 best dates rested on a mismatch, not an insight.** The CHEAP calls of May to July 2012 divided a price without refining by an EPS with it. They worked because the share was at its low
   after the spin-off (May 2012), which the model did not know.
4. **A class that turns when the accounts change is not a call.** RICH, CHEAP, RICH and CHEAP followed one another between April and December 2012 while the price stayed between $51 and $61 after the spin-off.

The four years are one recovery, one spin-off and the start of one oil-price fall: a handful of episodes, not 209 independent observations.

---

# 2014-2017

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed and pushed. Nothing was changed after them. Tables:
`retro/generators/cop/findings_tables.py 2014,2015,2016,2017`.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +14.3% | -48.0% to +96.4% | 77 | 89 | +3.9% | 138 |
| 2014 | 52 | -36.0% | -48.0% to -11.4% | 0 | 0 | -38.2% | 22 |
| 2015 | 53 | -16.7% | -25.4% to +22.0% | 0 | 0 | -24.6% | 26 |
| 2016 | 52 | +61.9% | +20.7% to +96.4% | 49 | 48 | +30.8% | 49 |
| 2017 | 52 | +35.6% | +12.3% to +54.9% | 28 | 41 | +41.4% | 41 |
| CHEAP | 135 | +36.5% | -40.9% to +96.4% | 74 | 86 | +26.9% | 90 |
| FAIR | 26 | -31.9% | -44.7% to +83.0% | 3 | 3 | -31.3% | 0 |
| RICH | 48 | -24.3% | -48.0% to +0.2% | 0 | 0 | -32.4% | 48 |

Over three years 28 of 209 cleared the hurdle and 46 beat SPY; none of 2014's or 2017's 104 dates did either. The largest drawdown within two years was -63.3% (2014-02-14), the
smallest -19.3% (2016-01-15).

**The class ranked the dates the right way, unlike 2010-2013, but it follows the calendar.** All 48 RICH calls (March 2014 to November 2015) held. CHEAP splits in two:

| CHEAP dates | Dates | Median 2-yr return | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|
| to 2016-01-29 | 38 | -5.1% | 4 | 3 |
| from 2016-02-05 (FY2015 out, FY2014's $5.30 kept) | 97 | see the 2016 and 2017 rows | 70 | 83 |

By distance to the EPP floor on the as-of date (the reading of 2008-2009, hypothesis 2 there):

| Price against the floor | Dates | Median 2-yr return | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|
| above it | 93 | -25.4% | 3 | 4 |
| at or below it | 116 | +40.3% | 74 | 85 |
| of these, to 2016-01-29 | 22 | +4.2% | 4 | 3 |

Prices were first below the floor on 2015-07-24, six months before the low of January and February 2016.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A stale pre-loss EPS worked as a mid-cycle anchor here.** The 100 dates priced on 2014's $5.30 while the company lost money did well because oil recovered. The same rule would have called a
   company cheap that never earned that again. The mean of the six usable years was $5.24, so on this ticker the accident and a mid-cycle figure are the same number.
2. **The distance to the EPP floor separated good from bad entries a second time** (2008-2009 was the first), and was again early: the 22 dates below it before February 2016 cleared the hurdle 4 times. Two episodes of one
   stock; no threshold follows from them.
3. **An oil company near its median multiple on good earnings was a poor buy again.** 2014's dates stood at 11-15x adjusted earnings, 36th to 82nd percentile; none cleared the hurdle or beat SPY, whatever their class. 2008 to July read the same.
4. **The dividend cut came near the low.** The 12 dates of the Q4 2015 print, after the cut to $0.25, cleared the hurdle 12 times. One event.
5. **BASE on the quarter's revenue growth turned the 2015 calls RICH while prices fell,** which held, and pushed BASE to +49.5%/yr in 2017 on the rebound, when the calls were CHEAP in any case.

The four years are one oil-price fall and one recovery: two episodes, not 209 independent observations.

---

# 2018-2021

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed and pushed. Nothing was changed after them. Tables:
`retro/generators/cop/findings_tables.py 2018,2019,2020,2021`.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +40.0% | -52.9% to +372.9% | 109 | 102 | +7.2% | 117 |
| 2018 | 52 | -37.1% | -52.9% to +19.9% | 0 | 0 | -25.8% | 48 |
| 2019 | 52 | +2.4% | -36.3% to +43.6% | 6 | 0 | -25.5% | 14 |
| 2020 | 53 | +177.1% | +17.8% to +372.9% | 51 | 50 | +108.7% | 20 |
| 2021 | 52 | +96.3% | +64.9% to +226.1% | 52 | 52 | +95.3% | 35 |
| CHEAP | 71 | +85.5% | -36.3% to +372.9% | 53 | 53 | +80.3% | 53 |
| FAIR | 41 | +25.8% | -13.4% to +240.1% | 18 | 12 | -8.6% | 5 |
| RICH | 97 | -0.6% | -52.9% to +211.0% | 38 | 37 | -8.3% | 59 |

Over three years 144 of 209 cleared the hurdle and 143 beat SPY: none of 2018's 52 dates, 40 (38) of 2019's 52. The largest drawdown within two years was -71.6% (dates between 2018-03-23 and 2018-09-28), the smallest -31.5% (2020-07-02).

**The calendar decides, not the class.** The two-year return turns on whether the date lies before or after the fall of March 2020. From 2020-02-28 every one of the 97 dates cleared the hurdle and beat SPY, whatever its class:

| Class and stretch | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| CHEAP, to 2020-02-21 | 18 | -15.6% | -36.3% to +19.9% | 0 | 0 |
| CHEAP, from 2020-02-28 | 53 | +118.2% | +64.9% to +372.9% | 53 | 53 |
| FAIR, to 2020-02-21 | 30 | +9.6% | -13.4% to +56.3% | 7 | 1 |
| FAIR, from 2020-02-28 | 11 | +188.0% | +118.2% to +240.1% | 11 | 11 |
| RICH, to 2020-02-21 | 64 | -33.3% | -52.9% to +62.5% | 5 | 4 |
| RICH, from 2020-02-28 | 33 | +135.3% | +86.1% to +211.0% | 33 | 33 |

By distance to the EPP floor on the as-of date (the reading of 2008-2009 and 2014-2017):

| Price against the floor | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| above it, to 2020-02-21 | 112 | -15.6% | -52.9% to +62.5% | 12 | 5 |
| above it, from 2020-02-28 | 80 | +121.8% | +64.9% to +240.1% | 80 | 80 |
| at or below it (2020-03-13 to 2020-11-13) | 17 | +252.6% | +198.8% to +372.9% | 17 | 17 |

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **2018's RICH was right for a wrong reason.** All 48 calls held, but the class came from FY2017's $0.60, not from a view on oil; with FY2017 excluded 43 RICH dates of the range turn CHEAP (`sens_cop_2018.py`). A call that rests on a
   year of near-zero earnings should be read as "no usable multiple", in either direction.
2. **The same mechanics were wrong in the slump and after it.** The 33 RICH dates from 2020-02-28 had a median two-year return of about +135%: BASE extrapolated revenue falls of 20% to 65%. BASE on one quarter's revenue calls a commodity producer dear near the low.
3. **2021's CHEAP was right, on a BASE of +62% to +250% a year that no reader should believe.** The 35 dates held because oil and gas prices rose, not because the arithmetic was sound.
4. **The distance to the EPP floor picked good entries a third time:** the 17 dates at or below it all cleared the hurdle. The 80 others after February 2020 did so too, with about half the median return. Three episodes of one stock; no threshold follows from them.
5. **An oil company near its median multiple on good earnings was a poor buy a third time.** The 13 CHEAP dates of February to April 2019, at 13.8-15.5x FY2018's $4.54, returned a median of -17.7%.

The four years are one oil-price peak, one collapse and one recovery: two or three episodes, not 209 independent observations.

# 2022-2026

Computed on 2026-12-23, after the 259 models, the README part and the firewall result were committed and pushed. Nothing was changed after them. Tables:
`retro/generators/cop/findings_tables.py 2022,2023,2024,2025,2026`. **Only the 155 dates to 2024-12-20 have a two-year return;** the 104 from 2024-12-27 wait for theirs.

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 155 | +3.1% | -25.0% to +55.5% | 25 | 27 | -2.0% | 40 |
| 2022 | 52 | +21.8% | -12.9% to +55.5% | 16 | 16 | +11.9% | 17 |
| 2023 | 52 | -10.0% | -25.0% to +14.7% | 0 | 0 | -7.4% | 0 |
| 2024 (to 12-20) | 51 | +9.2% | -9.5% to +50.4% | 9 | 11 | -8.3% | 23 |
| CHEAP | 114 | -2.3% | -25.0% to +50.4% | 18 | 17 | +1.6% | 23 |
| FAIR | 30 | +14.3% | -12.1% to +55.5% | 7 | 10 | -5.6% | 6 |
| RICH | 11 | +5.8% | -5.4% to +10.1% | 0 | 0 | -22.4% | 11 |

Over three years none of the 102 dates to 2023-12-15 cleared the hurdle and 2 beat SPY (-25.6% to +46.6%). The largest drawdown within two years was -38.1% (2023-04-14), the smallest -22.9% (2024-12-06).

**CHEAP did worse than FAIR.** CHEAP held on 23 of 114 dates and BUY on 17 of 109. The start date explains more than the class:

| Stretch | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| to 2022-07-29 | 30 | +33.6% | +4.2% to +55.5% | 16 | 16 |
| 2022-08-05 to 2024-07-26 | 104 | -5.1% | -25.0% to +21.8% | 0 | 0 |
| from 2024-08-02 | 21 | +27.8% | +14.2% to +50.4% | 9 | 11 |

By distance to the EPP floor on the as-of date (the reading of the earlier ranges):

| Price against the floor | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| below it (2023-02-03 to 2024-12-20) | 54 | -9.5% | -25.0% to +43.4% | 1 | 1 |
| up to 25% above | 36 | +19.1% | -1.7% to +50.4% | 8 | 10 |
| 25% to 50% above | 24 | +26.7% | -5.4% to +48.5% | 9 | 7 |
| 50% to 75% above | 20 | +17.9% | -2.8% to +38.2% | 3 | 5 |
| more than 75% above | 21 | -7.3% | -12.9% to +55.5% | 4 | 4 |

One year only, incomplete: the 50 CHEAP dates of 2025 with a one-year return (to 2025-12-19) have a median of +36.3% (-1.2% to +77.1%); 39 beat SPY.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A low multiple on peak earnings was a trap.** The 53 dates on FY2022's $13.52 (7.0-9.2x, all CHEAP and BUY) had returns of -25.0% to +14.7%; none cleared the hurdle or beat SPY. The rule takes the last full year as current EPS, however far above the
   quarters it stands. It is the mirror of 2018, when a year of near-zero earnings made the stock look dear.
2. **The distance to the EPP floor failed here.** In 2009, 2016 and 2020 the dates at or below the floor were good entries; of the 54 here one cleared the hurdle. The floor is a trough multiple times current EPS, so peak earnings lift it above the price. The earlier
   episodes were falls in the share price; here the anchor had risen.
3. **2022's CHEAP rested on BASE growth of +80% to +175% a year** and held on 17 of 46 dates, none after 2022-07-22.
4. **2024's RICH held on all 11 dates,** by the average price of months 12 to 24 (-22.4%), though the stock had recovered to a small gain at two years.
5. **2025's CHEAP cannot be judged yet.** It rests on FY2017's $0.60 as the first year of the growth rate (`sens_cop_2022.py`), so even a good result would not support the arithmetic.

The dates are one oil and gas price peak, its decline and the start of a recovery: two or three episodes, not 155 independent observations.

# COP across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py COP` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 482 | 241 (50%) | 46% | +26.6% | -6.2 | 45% |
| FAIR | 130 | 29 (22%) | 26% | +9.1% | -32.4 | 25% |
| RICH | 275 | 154 (56%) | 54% | +21.6% | -12.7 | 37% |
| All | 887 | 424 (48%) |  | +23.0% | -11.7 | 40% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 46.84-94.26 | 50/2/0 | -27.5% | -16.9 | 6 | 6 of 52 |
| 2009 | 35.36-54.85 | 53/0/0 | +61.5% | +34.8 | 52 | 52 of 53 |
| 2010 | 47.98-68.10 | 3/0/49 | +43.1% | +13.8 | 42 | 3 of 52 |
| 2011 | 62.51-80.79 | 0/13/39 | +23.6% | -7.0 | 22 | 39 of 52 |
| 2012 | 50.82-77.65 | 16/5/31 | +39.7% | -2.3 | 36 | 28 of 52 |
| 2013 | 57.02-74.06 | 40/13/0 | +6.2% | -26.3 | 1 | 1 of 53 |
| 2014 | 62.45-86.40 | 13/17/22 | -36.4% | -50.0 | 0 | 22 of 52 |
| 2015 | 45.39-69.88 | 21/6/26 | -16.7% | -35.6 | 0 | 26 of 53 |
| 2016 | 32.87-51.94 | 49/3/0 | +61.6% | +24.4 | 49 | 49 of 52 |
| 2017 | 42.65-55.50 | 52/0/0 | +35.6% | +10.0 | 28 | 41 of 52 |
| 2018 | 52.02-78.39 | 4/0/48 | -37.1% | -54.3 | 0 | 48 of 52 |
| 2019 | 50.42-70.18 | 14/29/9 | +2.4% | -47.1 | 6 | 14 of 52 |
| 2020 | 26.84-65.70 | 18/11/24 | +177.1% | +142.1 | 51 | 20 of 53 |
| 2021 | 40.03-75.72 | 35/1/16 | +96.3% | +92.5 | 52 | 35 of 52 |
| 2022 | 80.64-133.96 | 46/6/0 | +21.3% | -13.2 | 16 | 17 of 52 |
| 2023 | 94.39-124.86 | 52/0/0 | -10.4% | -57.4 | 0 | 0 of 52 |
| 2024 | 95.12-133.52 | 16/24/11 | +9.2% | -26.5 | 9 | 23 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 465 | +24.8% | -7.4 | 44% |
| tier ACCUMULATE | 96 | -17.6% | -39.7 | 25% |
| tier WATCHLIST | 97 | +24.0% | -19.0 | 24% |
| tier AVOID | 229 | +26.4% | -8.2 | 44% |
| price below the EPP floor | 255 | +42.2% | +12.2 | 62% |
| price above the EPP floor | 632 | +14.4% | -17.7 | 31% |
| CHEAP on the highest EPS of the history | 209 | +3.1% | -16.9 | 30% |
| CHEAP on a lower EPS | 273 | +36.5% | +9.0 | 57% |
| label holds in every robustness variant | 518 | +27.0% | -5.0 | 46% |
| label changes in some variant | 369 | +10.3% | -23.6 | 31% |

- **The labels added almost nothing.** CHEAP was right on 50% of its dates against 46% for calling every date CHEAP, RICH on 56% against 54%; FAIR
  (22% against 26%) did worse.
- **Whole years went one way whatever the label said.** 2016 (49 of 52) and 2018 (48 of 52) were right almost throughout; 2008 (6 of 52), 2013 (1 of
  53) and 2023 (0 of 52) were CHEAP on most dates and wrong.
- **The entry price ranked the returns best (Spearman -0.64), then the P/E percentile (-0.35), the EPP gap (-0.26) and Ratio B (-0.18); the adjusted
  gap (+0.21) has the right sign.** The first three are right inside all seventeen years. The proxy composite (-0.18) has the wrong sign. Read the
  year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all
  dates is the harder test.
- **Below the EPP floor 157 of 255 dates beat SPY, above it 196 of 632.** The floor worked in 2009 (48 of 51), 2016 (48 of 52), 2017 (37 of 45) and
  2020 (17 of 17). It failed in 2008 (0 of 12), 2015 (0 of 18) and 2023 (0 of 48), each time as the company's earnings were turning down.
- **CHEAP did worse on record earnings:** 30% of 209 dates beat SPY when the EPS in use was the highest of the history, 57% of 273 when it was lower.
- **The tiers do not rank:** BUY and AVOID both beat SPY on 44% of their dates.
- **The kind** is DURABLE to 2017-02-17 and CYCLICAL from the FY2016 10-K (2017-02-24). It changes the label only.
- **Not scored yet:** 51 CHEAP dates from late December 2024 returned a median of +35.1% in one year and 39 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into COP's method:** (1) for a producer the floor is worth reading only once earnings have already
  fallen; (2) CHEAP on a record year is a poor entry.
