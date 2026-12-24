# TXN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 TXN weekly dates from 2008-01-04 to 2013-12-31 (Texas Instruments Incorporated, NYSE, Nasdaq from January 2012: TXN). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The dates of 2008-2009 were scored only after the point-in-time build (366a223721), its controls, sensitivities and firewall entries (ea3741c9e8) and the README section with the firewall result (1ca561a970) were committed and pushed; the outcomes were
computed on 2026-12-24. Those of 2010-2013 were scored on the same day, after their build (a0d1ec8451), sensitivities and firewall entries (6ce93a096e) and README section with the firewall result (05e91dba0e) were pushed. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include dividends. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY). Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/txn/findings_tables.py 2008,2009,2010,2011,2012,2013`.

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
