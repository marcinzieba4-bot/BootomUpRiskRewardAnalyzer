# TXN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 TXN weekly dates from 2008-01-04 to 2026-12-18 (Texas Instruments Incorporated, NYSE, Nasdaq from January 2012: TXN). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The dates of 2008-2009 were scored only after the point-in-time build (366a223721), its controls, sensitivities and firewall entries (ea3741c9e8) and the README section with the firewall result (1ca561a970) were committed and pushed; the outcomes were
computed on 2026-12-24. Those of 2010-2013 were scored on the same day, after their build (a0d1ec8451), sensitivities and firewall entries (6ce93a096e) and README section with the firewall result (05e91dba0e) were pushed. Those of 2014-2017 followed, after their build (549b7f3497), sensitivities (b32eb2f3b4) and README section with the firewall result (b3a8a450c5) were pushed. Those of 2018-2021 followed on the same day, after their build (398be34e3d), sensitivities and controls (7be0ee935e) and README section with the firewall result (e4d38ac97e) were pushed. Those of 2022-2026 followed on the same day, after their build (be22995fc9), sensitivities (560549038e) and README section with the firewall result (54a51aba13) were pushed; they use closes to 2026-12-23. Dates to 2024-12-20 have a two-year result, those to 2023-12-22 a three-year one. Total returns include dividends. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY). Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/txn/findings_tables.py 2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025,2026`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -7.7% | -24.1% to +132.1% | 13 | 33 | -14.2% | 33 |
| FY07E $1.69 (2008-01-04 to 2008-01-18) | 3 | -12.0% | -13.9% to -10.2% | 0 | 2 | -29.9% | 2 |
| FY08E $1.83 (2008-01-24 to 2008-12-26) | 49 | -7.2% | -24.1% to +132.1% | 13 | 31 | -10.8% | 31 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | -12.0% | -13.9% to -10.2% | 0 | 2 | -29.9% | 2 |
| latest print Q4 FY07 (2008-01-24 to 2008-04-18) | 13 | -14.7% | -24.1% to -7.2% | 0 | 1 | -23.9% | 1 |
| latest print Q1 FY08 (2008-04-23 to 2008-07-18) | 13 | -12.5% | -22.0% to -5.2% | 0 | 7 | -19.4% | 7 |
| latest print Q2 FY08 (2008-07-23 to 2008-10-17) | 13 | +11.2% | -1.3% to +67.9% | 3 | 13 | +4.6% | 13 |
| latest print Q3 FY08 (2008-10-22 to 2008-12-26) | 10 | +116.4% | +56.0% to +132.1% | 10 | 10 | +66.6% | 10 |

- **CHEAP held on 33 of 52 dates, mostly by falling no further than the market.** Only 13 cleared the hurdle, all from 2008-10-03. SPY's own two-year return from these dates was -18.7% to +56.9%. The 19 misses run from 2008-01-18 to 06-27 ($28-32).
- **The class did not see the fall coming.** Entries to June sat through a drawdown of up to 58% (the lowest close is $13.77 on 2009-03-02), while the model said CHEAP and BUY, robust 8 of 8, throughout.
- **The anchor was the peak.** 2007's $1.83 was the highest EPS of the history. On it the price read as 15-18 times earnings to July 2008, close to the EPP floor, and the median two-year return of those entries was negative.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.95, the EPP gap at -0.94 and Ratio B at -0.93. The adjusted gap (+0.05) says nothing, and the proxy composite has the wrong sign (-0.52): it was
  highest on the Q4 2007 results, before the fall.
- Over three years all 52 dates beat SPY and 12 cleared the hurdle (+7.3% to +117.9%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +51.6% | +4.9% to +154.9% | 34 | 42 | +44.2% | 44 |
| FY08E $1.83 (2009-01-02 to 2009-01-23) | 4 | +132.5% | +108.5% to +132.9% | 4 | 4 | +77.5% | 4 |
| FY09E $1.45 (2009-01-28 to 2009-12-31) | 49 | +40.5% | +4.9% to +154.9% | 30 | 38 | +42.0% | 40 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +132.5% | +108.5% to +132.9% | 4 | 4 | +77.5% | 4 |
| latest print Q4 FY08 (2009-01-28 to 2009-04-17) | 12 | +117.5% | +100.1% to +154.9% | 12 | 12 | +73.7% | 12 |
| latest print Q1 FY09 (2009-04-22 to 2009-07-17) | 13 | +75.2% | +38.2% to +109.3% | 13 | 12 | +55.0% | 13 |
| latest print Q2 FY09 (2009-07-22 to 2009-10-16) | 13 | +19.8% | +4.9% to +40.5% | 2 | 5 | +32.4% | 6 |
| latest print Q3 FY09 (2009-10-21 to 2009-12-31) | 11 | +20.9% | +14.2% to +38.8% | 3 | 9 | +26.0% | 9 |

- **CHEAP held on 44 of 53 dates.** All 30 entries to 2009-07-22 cleared the hurdle; of the 23 after, four did (2009-10-16 to 11-06). The 9 misses are 2009-07-31 to 09-11, 12-04 and 12-31 ($23-27).
- **BASE was at its lowest near the best entries.** It read -37% to -22% a year from January to July 2009, on revenue guides against the year before, while those entries returned +38% to +155% in two years. The Q4 2009 guide lifted it to
  +22% to +25%; the entries on it returned +14% to +39%.
- The entry price ranks the two-year return at -0.96, the EPP gap at -0.95 and Ratio B at -0.97; the adjusted gap (+0.11) says nothing and the proxy composite again has the wrong sign (-0.63).
- Over three years 22 of 53 cleared the hurdle and 23 beat SPY (+16.9% to +141.6%).

## Across 2008-2009

- **The EPP floor split the dates; the class and the tier could not,** since both were the same on all 105. At or under the floor: 63 dates, median two-year return +75.2%, 44 cleared the hurdle. Above it: 42 dates, median +4.9%, 3 cleared.
- **The scenarios were too high.** The price two years on landed nearest BEAR on 58 dates, BASE on 30, BULL on 17 and XBULL on none. BULL's rate starts from 2003, a low year.
- One stock through one crash and recovery: weekly entries overlap, so 105 dates hold far fewer independent observations, and any rule that favours a low price would look good here.
- Hypotheses to test on other tickers and periods, not to adopt: (1) the EPP gap says more than Ratio B's tier when the history starts in a trough; (2) a peak-year anchor makes CHEAP unreliable for a cyclical company before its first revenue decline;
  (3) BASE from a year-on-year guide is lowest just after the low.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-10-01) | 39 | +26.0% | +5.7% to +52.5% | 12 | 19 | +24.8% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2010-10-08 to 2010-10-22) | 3 | +1.6% | +1.2% to +2.4% | 0 | 0 | +5.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-10-27 to 2010-11-12) | 2 | +2.3% | -0.5% to +2.3% | 0 | 0 | +2.1% | 0 |
| class FAIR, legacy tier AVOID (2010-11-05 to 2010-11-05) | 1 | -2.3% | -2.3% to -2.3% | 0 | 0 | -4.6% | 0 |
| class RICH, legacy tier AVOID (2010-11-19 to 2010-12-31) | 7 | -4.0% | -5.9% to -0.5% | 0 | 0 | -7.5% | 7 |
| FY09E $1.45 (2010-01-08 to 2010-01-22) | 3 | +30.6% | +17.0% to +50.1% | 1 | 3 | +28.8% | 3 |
| FY10E $1.15 (2010-01-27 to 2010-12-31) | 49 | +17.8% | -5.9% to +52.5% | 11 | 16 | +22.2% | 23 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | +30.6% | +17.0% to +50.1% | 1 | 3 | +28.8% | 3 |
| latest print Q4 FY09 (2010-01-27 to 2010-04-23) | 13 | +40.9% | +23.7% to +52.5% | 11 | 13 | +26.6% | 13 |
| latest print Q1 FY10 (2010-04-28 to 2010-07-16) | 12 | +23.2% | +11.3% to +28.4% | 0 | 3 | +24.9% | 3 |
| latest print Q2 FY10 (2010-07-21 to 2010-10-22) | 14 | +15.9% | +1.2% to +26.6% | 0 | 0 | +20.9% | 0 |
| latest print Q3 FY10 (2010-10-27 to 2010-12-31) | 10 | -2.3% | -5.9% to +2.3% | 0 | 0 | -6.9% | 7 |

- **CHEAP held on 19 of 42 dates.** The 12 that cleared the hurdle are entries of 2010-01-22 to 04-09 at $23-26. The 23 misses run from 2010-05-21 to 10-22: positive returns (+1% to +25%), but less than SPY.
- **RICH was right on all 7 dates** (2010-11-19 to 12-31, -5.9% to -0.5%), for a reason that lasted ten weeks: the price of $32-33 stood on 2009's $1.15 while the last four quarters were already at $2.37.
- Ratio B ranks the two-year return at Spearman -0.88, the entry price at -0.77 and the EPP gap at -0.75; the adjusted gap has the right sign here (+0.54).
- Over three years 24 of 52 cleared the hurdle and 26 beat SPY.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-21) | 3 | -0.1% | -1.2% to +2.6% | 0 | 0 | -11.1% | 3 |
| class CHEAP, legacy tier BUY (2011-01-26 to 2011-12-30) | 49 | +22.5% | -3.5% to +61.6% | 23 | 12 | +1.7% | 23 |
| FY10E $1.15 (2011-01-07 to 2011-01-21) | 3 | -0.1% | -1.2% to +2.6% | 0 | 0 | -11.1% | 3 |
| FY11E $2.62 (2011-01-26 to 2011-12-30) | 49 | +22.5% | -3.5% to +61.6% | 23 | 12 | +1.7% | 23 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | -0.1% | -1.2% to +2.6% | 0 | 0 | -11.1% | 3 |
| latest print Q4 FY10 (2011-01-26 to 2011-04-15) | 12 | +3.5% | -3.5% to +7.9% | 0 | 0 | -13.0% | 0 |
| latest print Q1 FY11 (2011-04-20 to 2011-07-22) | 14 | +12.1% | +1.4% to +27.5% | 0 | 0 | -5.1% | 0 |
| latest print Q2 FY11 (2011-07-27 to 2011-10-21) | 13 | +52.7% | +33.7% to +61.6% | 13 | 8 | +22.1% | 13 |
| latest print Q3 FY11 (2011-10-26 to 2011-12-30) | 10 | +51.5% | +35.1% to +59.6% | 10 | 4 | +23.2% | 10 |

- **CHEAP held on 23 of 49 dates, split by one fall in price.** All 26 entries from 2011-01-26 to 07-22 ($31-36) missed: -3.5% to +27.5%, behind SPY every time. All 23 from 07-27 cleared the hurdle ($25-32).
- **The class changed on the wrong side of the peak.** On 2011-01-26 the anchor moved from $1.15 to $2.62 and RICH became CHEAP at $34-35, near the year's high; the price then lost up to 32%. The best earnings year of the history made the multiple look low (the 2008 pattern again).
- The EPP gap ranks the return at -0.96, the price and Ratio B at -0.94; the proxy composite has the wrong sign (-0.92).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-07) | 33 | +74.0% | +34.5% to +93.9% | 33 | 31 | +55.1% | 33 |
| class FAIR, legacy tier ACCUMULATE (2012-01-25 to 2012-04-25) | 14 | +44.5% | +28.0% to +51.0% | 13 | 9 | +19.5% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2012-05-04 to 2012-12-28) | 5 | +79.9% | +55.8% to +87.3% | 5 | 5 | +52.2% | 5 |
| FY11E $2.62 (2012-01-06 to 2012-01-20) | 3 | +42.3% | +34.5% to +50.2% | 3 | 1 | +22.6% | 3 |
| FY12E $1.88 (2012-01-25 to 2012-12-28) | 49 | +71.3% | +28.0% to +93.9% | 48 | 44 | +51.8% | 49 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +42.3% | +34.5% to +50.2% | 3 | 1 | +22.6% | 3 |
| latest print Q4 FY11 (2012-01-25 to 2012-04-20) | 13 | +42.8% | +28.0% to +48.7% | 12 | 8 | +19.5% | 13 |
| latest print Q1 FY12 (2012-04-25 to 2012-07-20) | 13 | +73.7% | +51.0% to +90.0% | 13 | 13 | +49.3% | 13 |
| latest print Q2 FY12 (2012-07-25 to 2012-10-19) | 13 | +71.3% | +63.1% to +83.5% | 13 | 13 | +55.1% | 13 |
| latest print Q3 FY12 (2012-10-24 to 2012-12-28) | 10 | +85.4% | +79.6% to +93.9% | 10 | 10 | +56.3% | 10 |

- **CHEAP held on all 38 dates and FAIR on all 14.** 51 of 52 entries cleared the hurdle; over three years all 52 did and all beat SPY.
- FAIR and CHEAP both rose: FAIR from +28% to +51%, CHEAP from +34% to +94%. The best entries (+80% to +94%) are those of late 2012 at $28-31, under a BASE of -8.5% a year around the Wireless restructuring.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2013-01-04 to 2013-01-18) | 3 | +72.5% | +65.9% to +75.3% | 3 | 3 | +46.9% | 0 |
| class RICH, legacy tier AVOID (2013-01-24 to 2013-12-31) | 50 | +51.3% | +23.8% to +79.8% | 43 | 50 | +38.7% | 0 |
| FY12E $1.88 (2013-01-04 to 2013-01-18) | 3 | +72.5% | +65.9% to +75.3% | 3 | 3 | +46.9% | 0 |
| FY13E $1.51 (2013-01-24 to 2013-12-31) | 50 | +51.3% | +23.8% to +79.8% | 43 | 50 | +38.7% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-18) | 3 | +72.5% | +65.9% to +75.3% | 3 | 3 | +46.9% | 0 |
| latest print Q4 FY12 (2013-01-24 to 2013-04-19) | 13 | +73.0% | +65.7% to +79.8% | 13 | 13 | +43.0% | 0 |
| latest print Q1 FY13 (2013-04-24 to 2013-07-19) | 13 | +56.5% | +37.4% to +63.1% | 13 | 13 | +43.8% | 0 |
| latest print Q2 FY13 (2013-07-24 to 2013-10-18) | 13 | +31.5% | +23.8% to +37.3% | 6 | 13 | +31.9% | 0 |
| latest print Q3 FY13 (2013-10-23 to 2013-12-31) | 11 | +40.3% | +33.9% to +54.9% | 11 | 11 | +25.9% | 0 |

- **RICH failed on all 50 dates and FAIR on all 3.** Every entry beat SPY, 46 of 53 cleared the hurdle, and over three years all 53 did both. This is the worst year of the series for the class.
- **Why the class was wrong:** 2012's $1.51 held $735M of pre-tax charges and a revenue line that was being closed. On it the stock read as 22-29 times earnings; the EPP gap was +37% to +94%. No published full-year figure without the charges existed, so the rules kept $1.51. My own sum of $1.65 would not have changed one 2013 class.
- **No tested alternative would have caught it:** RICH stands on every 2013 date from 01-24 in all the sensitivity rows. A price at the 74th to 97th percentile of its own ten years was a poor warning while the mix of the business changed.
- Within the year a lower price was still better: the entry price, the EPP gap and Ratio B each rank the return at -0.81.

## Across 2010-2013

| Class | Dates | Median 2-yr total return | Cleared the hurdle | Beat SPY | Call held | Median 3-yr |
|---|---|---|---|---|---|---|
| CHEAP | 129 | +38.3% | 73 | 67 | 80 | +64.6% |
| FAIR | 20 | +44.5% | 16 | 12 | 14 | +82.4% |
| RICH | 60 | +40.3% | 43 | 50 | 10 | +77.6% |
| every date | 209 | +40.0% | 132 | 129 | 104 | +72.7% |

- **The class did not rank the returns.** RICH dates returned as much as CHEAP ones and beat SPY more often (50 of 60 against 67 of 129).
- **Within a year the price ranks the return, across the years nothing does:** the EPP gap reads -0.96 to -0.39 inside each year and -0.20 over the four; the price -0.94 to -0.74 inside and -0.11 over them. The floor that split 2008-2009 does not split these: at or under it 29 of 55 cleared the hurdle, above it 103 of 154.
- **Three of the class changes came with a Q4 release.** Two were badly timed: CHEAP on 2011-01-26, before a fall, and RICH on 2013-01-24, before a rise. FAIR on 2012-01-25 held.
- **The scenarios fit better than in 2008-2009:** the price two years on landed nearest BEAR on 43 dates, BASE on 78, BULL on 88 and XBULL on none.
- Entries overlap: 209 dates hold a handful of independent observations, in a rising market.
- Hypotheses to test on other tickers and periods, not to adopt: (1) for a cyclical company the last full year's EPS misleads most right after a peak year (CHEAP) and after a year of charges (RICH); (2) the EPP gap is of use inside one anchor year, not across anchors;
  (3) a RICH call says little when the company is leaving a business that weighs on its reported EPS.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +35.2% | +16.6% to +70.4% | 36 | 51 | +18.3% | 0 |
| FY13E $1.51 (2014-01-10 to 2014-01-17) | 2 | +22.9% | +16.6% to +22.9% | 0 | 2 | +25.2% | 0 |
| FY14E $1.91 (2014-01-23 to 2014-12-26) | 49 | +35.2% | +20.1% to +70.4% | 36 | 49 | +18.3% | 0 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-17) | 2 | +22.9% | +16.6% to +22.9% | 0 | 2 | +25.2% | 0 |
| latest print Q4 FY13 (2014-01-23 to 2014-04-17) | 13 | +27.0% | +20.1% to +34.6% | 2 | 13 | +18.7% | 0 |
| latest print Q1 FY14 (2014-04-25 to 2014-07-18) | 13 | +33.2% | +29.5% to +39.3% | 11 | 13 | +13.5% | 0 |
| latest print Q2 FY14 (2014-07-23 to 2014-10-17) | 13 | +51.8% | +41.7% to +70.4% | 13 | 13 | +20.3% | 0 |
| latest print Q3 FY14 (2014-10-22 to 2014-12-26) | 10 | +41.6% | +32.3% to +56.3% | 10 | 10 | +17.1% | 0 |

- **RICH failed on all 51 dates.** Every entry beat SPY and 36 cleared the hurdle; over three years all 51 did both. The 15 that missed it were bought from January to June at 22 to 29 times $1.51 or $1.91, and still returned +17% to +32%.
- The year is the one where a lower price did not help: price, P/E and EPP gap rank the return at +0.20 to +0.40. The later the entry, the more of 2016's rise fell inside its two years.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +59.2% | +35.8% to +97.4% | 53 | 53 | +39.4% | 0 |
| FY14E $1.91 (2015-01-02 to 2015-01-23) | 4 | +44.4% | +42.1% to +46.4% | 4 | 4 | +18.5% | 0 |
| FY15E $2.57 (2015-01-28 to 2015-12-31) | 49 | +68.5% | +35.8% to +97.4% | 49 | 49 | +39.9% | 0 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-23) | 4 | +44.4% | +42.1% to +46.4% | 4 | 4 | +18.5% | 0 |
| latest print Q4 FY14 (2015-01-28 to 2015-04-17) | 12 | +44.4% | +35.8% to +50.6% | 12 | 12 | +20.2% | 0 |
| latest print Q1 FY15 (2015-04-24 to 2015-07-17) | 13 | +54.4% | +49.4% to +72.2% | 13 | 13 | +35.1% | 0 |
| latest print Q2 FY15 (2015-07-24 to 2015-10-16) | 13 | +81.5% | +68.5% to +93.0% | 13 | 13 | +59.1% | 0 |
| latest print Q3 FY15 (2015-10-23 to 2015-12-31) | 11 | +77.9% | +69.1% to +97.4% | 11 | 11 | +42.1% | 0 |

- **RICH failed on all 53 dates,** each clearing the hurdle by itself. The best eight (+86% to +97%) are from 2015-09-18 to 12-31, at $47-57 and 18-22 times earnings.
- **BASE growth pointed the wrong way** (-0.88 within the year): the outlooks of July and October 2015, with revenue down 6% and 2% at their middle, came before the best returns.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +82.1% | +27.9% to +144.9% | 51 | 52 | +57.3% | 0 |
| FY15E $2.57 (2016-01-08 to 2016-01-22) | 3 | +142.5% | +125.2% to +144.9% | 3 | 3 | +71.8% | 0 |
| FY16E $2.82 (2016-01-29 to 2016-12-30) | 49 | +78.7% | +27.9% to +119.2% | 48 | 49 | +57.0% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-22) | 3 | +142.5% | +125.2% to +144.9% | 3 | 3 | +71.8% | 0 |
| latest print Q4 FY15 (2016-01-29 to 2016-04-22) | 13 | +104.4% | +77.2% to +119.2% | 13 | 13 | +61.3% | 0 |
| latest print Q1 FY16 (2016-04-29 to 2016-07-22) | 13 | +90.4% | +82.1% to +98.7% | 13 | 13 | +59.1% | 0 |
| latest print Q2 FY16 (2016-07-27 to 2016-10-21) | 13 | +63.9% | +46.8% to +69.4% | 13 | 13 | +50.4% | 0 |
| latest print Q3 FY16 (2016-10-28 to 2016-12-30) | 10 | +35.8% | +27.9% to +47.9% | 9 | 10 | +48.2% | 0 |

- **RICH failed on all 52 dates;** 51 cleared the hurdle. From January 2016 at $50 the stock returned +145% in two years, the best entry of the range, on a date with BASE at about -2% before the buyback.
- Within the year the entry price ranks the return at -0.94 and the EPP gap at -0.93, the clearest ordering of the range.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +44.9% | +23.7% to +64.2% | 41 | 52 | +30.9% | 0 |
| FY16E $2.82 (2017-01-06 to 2017-01-20) | 3 | +37.8% | +31.7% to +39.4% | 2 | 3 | +40.9% | 0 |
| FY17E $3.48 (2017-01-26 to 2017-12-29) | 49 | +45.4% | +23.7% to +64.2% | 39 | 49 | +30.6% | 0 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-20) | 3 | +37.8% | +31.7% to +39.4% | 2 | 3 | +40.9% | 0 |
| latest print Q4 FY16 (2017-01-26 to 2017-04-21) | 13 | +43.6% | +36.8% to +56.4% | 13 | 13 | +32.5% | 0 |
| latest print Q1 FY17 (2017-04-27 to 2017-07-21) | 13 | +47.8% | +34.3% to +56.1% | 13 | 13 | +31.8% | 0 |
| latest print Q2 FY17 (2017-07-27 to 2017-10-20) | 13 | +56.0% | +41.9% to +64.2% | 13 | 13 | +30.1% | 0 |
| latest print Q3 FY17 (2017-10-26 to 2017-12-29) | 10 | +29.7% | +23.7% to +31.1% | 0 | 10 | +15.0% | 0 |

- **RICH failed on all 52 dates by the check, but less plainly at the end:** the 10 entries from 2017-10-26 on, at 28 to 30 times $3.48, returned +24% to +31% and none cleared the hurdle. They beat SPY by 0 to 9 points.
- The last four quarters' EPS already stood at $4.28 then, so the multiple on current earnings was 22-24, not 28-30.

## Across 2014-2017

| Class | Dates | Median 2-yr total return | Cleared the hurdle | Beat SPY | Call held | Median 3-yr |
|---|---|---|---|---|---|---|
| RICH (every date) | 208 | +49.8% | 181 | 208 | 0 | +85.9% |

- **One class on every date carries no information, and it was wrong on every date.** All 208 entries beat SPY over two years, and over three.
- **Why:** the rules allow no growth beyond the next quarter's revenue, the buyback and the ten-year record of EPS. TI's gross margin rose from 54% to 65% and its operating margin from 23% to 43% while revenue grew by a tenth from 2013 to 2016. The margin signals saw part of it, but they weigh on the composite and not
  on a scenario's EPS. The price two years on landed nearest XBULL on 132 dates and BULL on 76, never BASE or BEAR.
- **The multiple rose too:** the ten-year median stayed at 18-19 times earnings while the stock went from 22 to 30. Neither half alone explains the returns.
- **The order inside RICH was better than the label:** over the four years the P/E ranks the return at -0.68 and the EPP gap at -0.59. Below 21 times earnings (40 dates) the median was +86%, from 21 to 25 (112 dates) +51%, at 25 or more (56 dates) +41%. The 26 dates nearest to FAIR (2015-08-21 to 2016-02-12) had a median of +87% and none under +69%.
- **BASE growth ranks it at -0.67:** the weakest outlooks came with the lowest prices.
- **No tested alternative would have caught it.** The largest change, the last four quarters' EPS with a two-year window, turns 13 dates to FAIR and none to CHEAP.
- Entries overlap, in a rising market: 208 dates hold a handful of independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) when gross and operating margins rise for several quarters while revenue stands still, scenarios built on revenue growth understate EPS; (2) a class that never changes over years should be read by the order of its P/E or EPP gap;
  (3) for a cyclical company a weak outlook at a middling multiple is a better entry than a strong one at a high multiple.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +23.8% | -9.4% to +87.5% | 20 | 40 | +12.4% | 11 |
| FY17E $3.48 (2018-01-05 to 2018-01-19) | 3 | +20.5% | +17.7% to +22.5% | 0 | 1 | +3.5% | 2 |
| FY18E $3.61 (2018-01-25 to 2018-12-28) | 49 | +24.3% | -9.4% to +87.5% | 20 | 39 | +13.7% | 9 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-19) | 3 | +20.5% | +17.7% to +22.5% | 0 | 1 | +3.5% | 2 |
| latest print Q4 FY17 (2018-01-25 to 2018-04-20) | 13 | +15.7% | -9.4% to +34.2% | 2 | 9 | +14.2% | 4 |
| latest print Q1 FY18 (2018-04-26 to 2018-07-20) | 13 | +16.9% | +7.4% to +24.3% | 0 | 7 | +7.3% | 5 |
| latest print Q2 FY18 (2018-07-26 to 2018-10-19) | 13 | +33.6% | +20.1% to +60.2% | 8 | 13 | +12.4% | 0 |
| latest print Q3 FY18 (2018-10-25 to 2018-12-28) | 10 | +72.8% | +60.5% to +87.5% | 10 | 10 | +36.7% | 0 |

- **RICH held on 11 of 52 dates,** all bought from January to June at 30 to 34 times earnings. Of the 26 entries of that half-year two cleared the hurdle, both in February.
- **The end of the year was the failure:** the 10 entries from 2018-10-25 to 12-28, at $90-100, returned +60% to +88%, after an outlook of -4% to +4% and a chief executive's word that demand slowed "across most markets".
- Within the year the P/E's own percentile and BASE growth rank the return best (-0.71 and -0.72, the lower the better). Over three years all 52 cleared the hurdle.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 25 | +62.5% | +49.0% to +82.1% | 25 | 24 | +39.1% | 0 |
| class RICH, legacy tier WATCHLIST (2019-01-25 to 2019-11-22) | 26 | +72.4% | +58.5% to +89.1% | 26 | 26 | +36.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-02-01 to 2019-02-01) | 1 | +76.1% | +76.1% to +76.1% | 1 | 1 | +32.8% | 0 |
| FY18E $3.61 (2019-01-04 to 2019-01-18) | 3 | +80.8% | +77.1% to +82.1% | 3 | 3 | +35.0% | 0 |
| FY19E $5.59 (2019-01-25 to 2019-12-27) | 49 | +67.3% | +49.0% to +89.1% | 49 | 48 | +38.6% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-18) | 3 | +80.8% | +77.1% to +82.1% | 3 | 3 | +35.0% | 0 |
| latest print Q4 FY18 (2019-01-25 to 2019-04-18) | 13 | +72.4% | +61.4% to +82.3% | 13 | 13 | +29.1% | 0 |
| latest print Q1 FY19 (2019-04-25 to 2019-07-19) | 13 | +72.5% | +58.5% to +89.1% | 13 | 13 | +41.5% | 0 |
| latest print Q2 FY19 (2019-07-25 to 2019-10-18) | 13 | +58.1% | +52.2% to +64.3% | 13 | 12 | +38.1% | 0 |
| latest print Q3 FY19 (2019-10-24 to 2019-12-27) | 10 | +66.8% | +49.0% to +74.6% | 10 | 10 | +51.8% | 0 |

- **RICH failed on all 51 dates and FAIR on its one:** every entry cleared the hurdle, and 51 of 52 beat SPY.
- **The class was a verdict on the outlooks,** whose middles lay 8% to 14% below the year before from 2019-01-25 on; the multiple was 18 to 24, against a median of 19. The two years that followed ended in the rebound of 2021.
- WATCHLIST did better than AVOID by 10 points (+72% against +63%), and the one FAIR date returned +76%, no better than its neighbours.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +33.5% | +2.5% to +92.9% | 28 | 44 | +40.8% | 7 |
| FY19E $5.59 (2020-01-03 to 2020-01-17) | 3 | +48.0% | +46.8% to +55.3% | 3 | 3 | +43.4% | 0 |
| FY20E $5.24 (2020-01-24 to 2020-12-31) | 50 | +33.2% | +2.5% to +92.9% | 25 | 41 | +40.1% | 7 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-17) | 3 | +48.0% | +46.8% to +55.3% | 3 | 3 | +43.4% | 0 |
| latest print Q4 FY19 (2020-01-24 to 2020-04-17) | 13 | +57.4% | +29.1% to +92.9% | 12 | 11 | +63.8% | 1 |
| latest print Q1 FY20 (2020-04-23 to 2020-07-17) | 13 | +37.5% | +24.8% to +64.6% | 9 | 10 | +48.2% | 2 |
| latest print Q2 FY20 (2020-07-23 to 2020-10-16) | 13 | +25.4% | +2.5% to +47.1% | 4 | 12 | +27.8% | 1 |
| latest print Q3 FY20 (2020-10-22 to 2020-12-31) | 11 | +13.6% | +6.1% to +20.3% | 0 | 8 | +7.9% | 3 |

- **RICH held on 7 of 53 dates.** Price, P/E and EPP gap rank the return at -0.93 to -0.95, the clearest year of the range: +90% to +93% from $98-100 in March and early April, +6% to +20% from $145-167 from 2020-10-22 on.
- The outlook of April 2020 (BASE at -18% a year) stood for 13 dates that returned +25% to +65%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -4.3% | -20.9% to +12.6% | 0 | 6 | -9.9% | 46 |
| FY20E $5.24 (2021-01-08 to 2021-01-22) | 3 | +7.5% | +5.3% to +11.1% | 0 | 2 | -1.1% | 1 |
| FY21E $5.97 (2021-01-28 to 2021-12-31) | 49 | -4.6% | -20.9% to +12.6% | 0 | 4 | -10.1% | 45 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-22) | 3 | +7.5% | +5.3% to +11.1% | 0 | 2 | -1.1% | 1 |
| latest print Q4 FY20 (2021-01-28 to 2021-04-23) | 13 | +3.4% | -4.2% to +12.6% | 0 | 4 | -4.9% | 9 |
| latest print Q1 FY21 (2021-04-29 to 2021-07-16) | 12 | -3.0% | -6.7% to +2.2% | 0 | 0 | -9.5% | 12 |
| latest print Q2 FY21 (2021-07-23 to 2021-10-22) | 14 | -7.8% | -20.9% to +3.1% | 0 | 0 | -10.1% | 14 |
| latest print Q3 FY21 (2021-10-28 to 2021-12-31) | 10 | -14.7% | -18.7% to -4.3% | 0 | 0 | -10.5% | 10 |

- **RICH held on 46 of 52 dates,** and no entry cleared the hurdle in two years or in three. 44 of the 52 prices two years on landed nearest BASE.
- From 2021-01-28 the multiple was 28 to 34 times $5.97; on the last four quarters' EPS ($6.60 to $7.79 from April) it was 24 to 29.
- BASE at +21% to +35% a year, from outlooks measured against the pandemic quarters, did not hide the price: the EPP gap ranks the return at -0.73.

## Across 2018-2021

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| RICH | 208 | +29.1% | -20.9% to +92.9% | 99 | 140 | 64 |
| FAIR | 1 | +76.1% | +76.1% to +76.1% | 1 | 1 | 0 |
| P/E below 21 | 32 | +72.5% | +61.4% to +92.9% | 32 | 31 | 0 |
| P/E 21 to 25 | 45 | +56.1% | +24.8% to +74.6% | 42 | 41 | 2 |
| P/E 25 to 28 | 30 | +44.5% | +15.7% to +87.5% | 18 | 28 | 2 |
| P/E 28 to 31 | 45 | +11.4% | -9.4% to +59.8% | 7 | 28 | 17 |
| P/E 31 or more | 57 | -2.2% | -20.9% to +33.6% | 1 | 13 | 43 |

- **One class on 208 of 209 dates: RICH was wrong on 144, right on 64,** and right almost only where the multiple was highest: 60 of the 64 stood at 28 times earnings or more, and 46 are from 2021.
- **The order inside RICH was good again:** over the four years the P/E and the EPP gap rank the return at -0.87 (2014-2017: -0.68 and -0.59). Below 21 times earnings all 32 entries cleared the hurdle; at 31 times or more one of 57 did.
- **BASE growth ranks it at -0.75, the wrong way round:** 77 of the 91 entries with a falling outlook cleared the hurdle, 23 of 79 with BASE from 0% to 15%, and none of 39 at 15% or more.
- **The tax charge in 2017's EPS made no difference:** at $4.36 the class is the same on every date but one.
- **A shorter window** would have moved up to 52 dates to FAIR or CHEAP; which of them would have paid was not scored.
- Entries overlap, and one rise and one standstill explain most of the table: 209 dates hold a handful of independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) for a cyclical company with high margins, a negative outlook at the median multiple of its own ten years is an entry, not a warning; (2) growth measured against a quarter hit by a shock should not raise BASE;
  (3) where the class never changes, the P/E against its own history carries the information.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-21) | 3 | -2.6% | -6.6% to +4.4% | 0 | 0 | -6.2% | 3 |
| class CHEAP, legacy tier BUY (2022-01-27 to 2022-12-30) | 48 | +20.4% | -2.3% to +47.5% | 9 | 0 | +2.3% | 9 |
| class FAIR, legacy tier BUY (2022-08-12 to 2022-08-12) | 1 | +9.1% | +9.1% to +9.1% | 0 | 0 | -7.3% | 0 |
| FY21E $5.97 (2022-01-07 to 2022-01-21) | 3 | -2.6% | -6.6% to +4.4% | 0 | 0 | -6.2% | 3 |
| FY22E $8.26 (2022-01-27 to 2022-12-30) | 49 | +20.0% | -2.3% to +47.5% | 9 | 0 | +2.2% | 9 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-21) | 3 | -2.6% | -6.6% to +4.4% | 0 | 0 | -6.2% | 3 |
| latest print Q4 FY21 (2022-01-27 to 2022-04-22) | 13 | +1.5% | -2.3% to +8.0% | 0 | 0 | -4.0% | 0 |
| latest print Q1 FY22 (2022-04-28 to 2022-07-22) | 13 | +30.8% | +6.5% to +37.7% | 3 | 0 | +4.1% | 3 |
| latest print Q2 FY22 (2022-07-28 to 2022-10-21) | 13 | +28.9% | +3.8% to +47.5% | 5 | 0 | +6.0% | 5 |
| latest print Q3 FY22 (2022-10-27 to 2022-12-30) | 10 | +21.9% | +16.9% to +38.5% | 1 | 0 | +10.7% | 1 |

- **CHEAP held on 9 of 48 dates and no entry beat SPY.** The nine were bought at $148 to $163, between June and October.
- The price ranks the return at -0.76 within the year, and the P/E, its percentile and the EPP gap at -0.77. BASE growth says nothing (-0.08).
- Over three years none of the 52 cleared the hurdle and none beat SPY: the CHEAP label rested on ten-year growth of 20.8% a year, measured from 2012's low, just as earnings peaked.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-08) | 18 | +17.2% | +7.2% to +28.7% | 0 | 0 | +19.7% | 0 |
| class RICH, legacy tier BUY (2023-02-03 to 2023-12-29) | 26 | +14.8% | -9.8% to +29.1% | 0 | 0 | +8.9% | 26 |
| class FAIR, legacy tier BUY (2023-02-10 to 2023-09-15) | 8 | +16.1% | -11.9% to +22.2% | 0 | 0 | +9.8% | 0 |
| FY22E $8.26 (2023-01-06 to 2023-01-20) | 3 | +15.6% | +12.5% to +17.2% | 0 | 0 | +7.7% | 0 |
| FY23E $9.41 (2023-01-26 to 2023-12-29) | 49 | +16.1% | -11.9% to +29.1% | 0 | 0 | +12.7% | 26 |
| latest print Q3 FY22 (2023-01-06 to 2023-01-20) | 3 | +15.6% | +12.5% to +17.2% | 0 | 0 | +7.7% | 0 |
| latest print Q4 FY22 (2023-01-26 to 2023-04-21) | 13 | +8.5% | -11.9% to +24.8% | 0 | 0 | +8.9% | 5 |
| latest print Q1 FY23 (2023-04-27 to 2023-07-21) | 13 | +21.2% | +4.3% to +28.9% | 0 | 0 | +10.4% | 12 |
| latest print Q2 FY23 (2023-07-27 to 2023-10-20) | 13 | +21.6% | +10.0% to +29.1% | 0 | 0 | +16.3% | 6 |
| latest print Q3 FY23 (2023-10-26 to 2023-12-29) | 10 | +14.6% | +7.2% to +24.8% | 0 | 0 | +19.9% | 3 |

- **No entry cleared the hurdle or beat SPY over two years,** so RICH held on all 26 dates and CHEAP and FAIR on none. The three classes returned nearly the same (medians +15% to +17%): the line between them, which moved with a few dollars of price, carried no information.
- The lowest multiples of the ten years, 15 to 17 times $9.41 in the autumn, were on an EPS that then fell to $5.20. The entries of October and November returned +7% to +29%.
- Over three years 35 of the 51 dates with a result cleared the hurdle, helped by the price of 2026.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2024-01-05 to 2024-01-12) | 2 | +21.2% | +13.8% to +21.2% | 0 | 0 | +10.8% | 0 |
| class RICH, legacy tier BUY (2024-01-19 to 2024-01-19) | 1 | +16.5% | +16.5% to +16.5% | 0 | 0 | +5.2% | 1 |
| class RICH, legacy tier AVOID (2024-01-25 to 2024-12-20) | 48 | +47.8% | +14.8% to +70.7% | 38 | 36 | +11.2% | 9 |
| FY23E $9.41 (2024-01-05 to 2024-01-19) | 3 | +16.5% | +13.8% to +21.2% | 0 | 0 | +10.7% | 1 |
| FY24E $7.07 (2024-01-25 to 2024-12-20) | 48 | +47.8% | +14.8% to +70.7% | 38 | 36 | +11.2% | 9 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-19) | 3 | +16.5% | +13.8% to +21.2% | 0 | 0 | +10.7% | 1 |
| latest print Q4 FY23 (2024-01-25 to 2024-04-19) | 13 | +30.4% | +14.8% to +50.7% | 6 | 5 | +11.6% | 7 |
| latest print Q1 FY24 (2024-04-25 to 2024-07-19) | 13 | +60.8% | +48.2% to +70.7% | 13 | 13 | +6.6% | 0 |
| latest print Q2 FY24 (2024-07-25 to 2024-10-18) | 13 | +43.8% | +25.9% to +54.6% | 11 | 9 | +13.8% | 2 |
| latest print Q3 FY24 (2024-10-24 to 2024-12-20) | 9 | +49.9% | +31.0% to +66.5% | 8 | 9 | +25.5% | 0 |

- **RICH held on 10 of 49 scored dates.** 38 of the 48 entries at 22 to 31 times $7.07 cleared the hurdle, 36 beat SPY, and 35 of the 51 prices landed nearest XBULL. The class was right on earnings, which fell again, and wrong on the price.
- The entry price and the EPP gap rank the return the wrong way round for the first time since 2014 (+0.16 and +0.25), and so does the P/E percentile (+0.33): the two-year date falls in the rise of 2026.
- The average price of months 12 to 24 lay only 11% above the entry. A result measured on one closing day in 2026 says as much about that day as about the entry.
- 2024-12-27 has no two-year result yet.

## 2025 and 2026 (103 dates, none with a two-year result)

- RICH and AVOID on all. One year on, the 51 entries from 2025-01-03 to 2025-12-19 returned -4% to +94% (median +52%): 41 gained 15% or more and 41 beat SPY. So far the class looks wrong again; the two-year results come from January 2027 on.
- The 25 entries of 2026 with a six-month result returned -14% to +67% (median +25%).

## Across 2022-2026

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 66 | +19.5% | -2.3% to +47.5% | 9 | 0 | 9 |
| FAIR | 11 | +13.8% | -11.9% to +22.2% | 0 | 0 | 0 |
| RICH | 78 | +31.3% | -9.8% to +70.7% | 38 | 36 | 39 |
| P/E below 18 | 29 | +19.3% | +4.3% to +47.5% | 2 | 0 | 11 |
| P/E 18 to 20 | 40 | +21.2% | -11.9% to +40.0% | 7 | 0 | 25 |
| P/E 20 to 23 | 39 | +16.9% | -2.3% to +50.7% | 4 | 4 | 0 |
| P/E 23 to 27 | 14 | +35.6% | +14.8% to +66.5% | 7 | 6 | 7 |
| P/E 27 or more | 33 | +47.4% | -6.6% to +70.7% | 27 | 26 | 5 |

- **The order turned round.** RICH beat CHEAP by 12 points in the median, and the P/E ranks the return at +0.41 over the 155 scored dates (2018-2021: -0.87). Within 2022 and 2023 it still ranked the right way (-0.77 and -0.33); between the years it did not.
- **A low multiple stood on peak earnings, a high one on low earnings.** CHEAP came at $8.26 and $9.41 a share, the highest of the history, and was followed by two years of falling EPS. RICH came at $7.07 and $5.20, followed by a recovery and a price of 48 to 56 times the last full year.
- The scored dates end in December 2024; the 104 later ones, all RICH, are open.
- Hypotheses to test on other tickers and periods, not to adopt: (1) for a cyclical company, a low P/E on the highest EPS of its history is a warning; (2) ten-year growth measured from a low year to a high one overstates BULL; (3) an anchor that lags by up to two years should be read beside the last four quarters.

## Across 2008-2026 (all years)

Hindsight, from `python3 retro/tools/all_years_summary.py TXN`; `--check` compares the tables below with the archive. 990 dates, of which 886 have a two-year result (2008-01-04 to 2024-12-20).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 300 | 166 (55%) | 70% | +26.0% | -1.0 | 47% |
| FAIR | 32 | 14 (44%) | 41% | +34.5% | -4.7 | 41% |
| RICH | 554 | 113 (20%) | 29% | +42.6% | +16.3 | 78% |
| All | 886 | 293 (33%) |  | +37.6% | +8.5 | 66% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 14.35-32.48 | 52/0/0 | -8.6% | +3.2 | 13 | 33 of 52 |
| 2009 | 14.35-26.85 | 53/0/0 | +51.6% | +15.1 | 34 | 44 of 53 |
| 2010 | 22.97-32.82 | 42/3/7 | +20.5% | -8.8 | 12 | 26 of 52 |
| 2011 | 24.82-36.27 | 49/0/3 | +19.0% | -13.7 | 23 | 26 of 52 |
| 2012 | 26.63-33.93 | 38/14/0 | +69.5% | +25.4 | 51 | 52 of 52 |
| 2013 | 31.82-43.91 | 0/3/50 | +54.4% | +21.3 | 46 | 0 of 53 |
| 2014 | 41.95-55.58 | 0/0/51 | +35.2% | +22.5 | 36 | 0 of 51 |
| 2015 | 45.96-59.28 | 0/0/53 | +59.2% | +39.0 | 53 | 0 of 53 |
| 2016 | 48.03-74.43 | 0/0/52 | +81.1% | +48.5 | 51 | 0 of 52 |
| 2017 | 74.15-104.44 | 0/0/52 | +44.5% | +21.7 | 41 | 0 of 52 |
| 2018 | 90.41-116.83 | 0/0/52 | +23.1% | +4.7 | 20 | 11 of 52 |
| 2019 | 92.90-130.14 | 0/1/51 | +68.2% | +19.3 | 52 | 0 of 52 |
| 2020 | 97.60-166.52 | 0/0/53 | +33.5% | +4.3 | 28 | 7 of 53 |
| 2021 | 167.94-200.65 | 0/0/52 | -4.3% | -7.3 | 0 | 46 of 52 |
| 2022 | 148.34-187.01 | 48/1/3 | +19.4% | -16.8 | 9 | 12 of 52 |
| 2023 | 144.01-186.01 | 18/8/26 | +15.9% | -35.5 | 0 | 26 of 52 |
| 2024 | 159.20-220.29 | 0/2/49 | +45.8% | +7.4 | 38 | 10 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 330 | +22.9% | -4.9 | 42% |
| tier ACCUMULATE | 26 | +47.1% | +8.2 | 69% |
| tier WATCHLIST | 28 | +72.3% | +24.9 | 93% |
| tier AVOID | 502 | +42.6% | +16.3 | 81% |
| price below the EPP floor | 118 | +48.0% | +7.7 | 63% |
| price above the EPP floor | 768 | +36.5% | +8.9 | 67% |
| CHEAP on the highest EPS of the history | 174 | +17.0% | -10.9 | 29% |
| CHEAP on a lower EPS | 126 | +43.4% | +14.3 | 73% |
| label holds in every robustness variant | 715 | +37.5% | +9.1 | 70% |
| label changes in some variant | 171 | +40.0% | -0.6 | 50% |

"The same call on every date" is how often that label would have been right had it stood on all 886 dates.

- **The labels did worse than a fixed call.** CHEAP was right on 55% of its dates, but CHEAP on every date would have been right on 70%. RICH was right on 20%, against 29% on every date. RICH had the best median return (+42.6%, 16 points ahead of SPY) and CHEAP the worst (+26.0%, 1 point behind).
- **The stock beat its hurdle on 507 of 886 dates (57%).** For a company that grew and was priced ever higher, RICH from 2013 to 2020 was wrong on 396 of 414 dates.
- **The best years to avoid were called:** RICH held on 46 of 52 dates in 2021 and on all 26 in 2023. They are 72 of RICH's 113 right calls.
- **Within a year a lower price paid.** The entry price and the EPP gap rank the two-year return the right way in 15 of the 17 scored years, and the P/E's percentile in 14; 2014 and 2024 are the exceptions for all three, and 2021 for the percentile. Over all dates together the same signals say little (-0.26, -0.20 and -0.06), because the level of the multiple moved from
  about 10 times earnings in late 2008 to above 30.
- **Ratio B** ranks the right way in 16 of 17 years and not at all across them (+0.06). The proxy composite, built from the latest quarter's growth and margins, ranks the wrong way in 11 of 17 years (-0.37 over all dates): good quarters were poor entries.
- **CHEAP on a peak was the weak call.** On the highest EPS of the history it returned a median of +17.0% and beat SPY on 29% of dates; on a lower EPS +43.4% and 73%. The first group is mostly 2008, 2011 and 2022-2023, the second 2009, 2010 and 2012.
- **A price below the EPP floor** (118 dates in 2008, 2009, 2011 and 2012) returned +48.0% against +36.5% above it, but beat SPY less often (63% against 67%).
- **Agreement among the eight robustness variants did not help:** the label was right on 30% of the dates where all agree and on 48% where they do not. Agreement mostly marks RICH dates far above the line.
- The dates overlap and rest on about three cycles in the business: a few independent observations, not 886.
- **Open:** 104 dates from 2024-12-27 on, all RICH. At one year 41 of the 52 with a result beat SPY. The last date, 2026-12-18, is RICH and AVOID at $299.90, 55 times $5.45.
