# GLW retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 GLW weekly dates from 2008-01-04 to 2026-12-18 (Corning Incorporated, NYSE: GLW). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The dates were scored only after the point-in-time build (b629e65b0d), its README section and sensitivities (58066a0793) and the firewall result (afadf33d5d) were committed and pushed; the outcomes were computed on 2026-12-25. Every date to 2024-12-20 has a two-year result and every date to 2023-12-22 a three-year one; later windows were still open.
Total returns include dividends. The 15%/yr hurdle is 32.2% over two years. "Call held" means: a CHEAP call cleared the hurdle or beat the benchmark (SPY); a RICH call did neither. Medians of an even count take the upper middle value.
For 2010-2013 the same order held: build (47ff22a7b), sensitivities and firewall plant (2a9efe87d), README section and firewall result (2d76552c6), then the outcomes, on 2026-12-25.
For 2014-2017 likewise: build (e73704691e), sensitivities (9f38c52ab3), README section, checks and firewall result (a2d52840d0), then the outcomes, on 2026-12-25.
For 2018-2021 likewise: build (ae5433b45d), sensitivities and firewall plant (8671fec36d), README section, checks and firewall result (02cb6e8a34), then the outcomes, on 2026-12-25.
For 2022-2026 likewise: build and sensitivities (f7b60c7d46), README section, checks and firewall result (d9adbccebf), then the outcomes, on 2026-12-25.
The tables come from `python3 retro/generators/glw/findings_tables.py 2008,2009` and `... 2010,2011,2012,2013`, `... 2014,2015,2016,2017`, `... 2018,2019,2020,2021`, `... 2022,2023,2024`; the ranks from `findings_ranks_2010.py`, with the years as its argument from 2014.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -14.5% | -37.4% to +127.6% | 12 | 22 | -22.1% | 22 |
| FY07E $1.16 (2008-01-04 to 2008-01-25) | 4 | -9.6% | -14.5% to -7.5% | 0 | 3 | -32.1% | 3 |
| FY08E $1.34 (2008-01-29 to 2008-12-26) | 48 | -17.4% | -37.4% to +127.6% | 12 | 19 | -16.8% | 19 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | -9.6% | -14.5% to -7.5% | 0 | 3 | -32.1% | 3 |
| latest print Q4 FY07 (2008-01-29 to 2008-04-25) | 13 | -20.8% | -23.2% to -16.3% | 0 | 0 | -32.9% | 0 |
| latest print Q1 FY08 (2008-04-30 to 2008-07-25) | 13 | -26.4% | -37.4% to -10.2% | 0 | 0 | -34.5% | 0 |
| latest print Q2 FY08 (2008-07-31 to 2008-10-24) | 13 | +1.8% | -23.1% to +78.4% | 3 | 10 | +5.8% | 10 |
| latest print Q3 FY08 (2008-10-30 to 2008-12-26) | 9 | +120.6% | +85.1% to +127.6% | 9 | 9 | +106.0% | 9 |

- **CHEAP held on 22 of 52 dates.** Only 12 cleared the hurdle, all from 2008-10-10 on ($8-12). The 30 misses run from 2008-01-25 to 08-29 ($20-28): -10% to -37% in two years, and behind SPY on each.
- **The class did not see the fall coming.** From January to July the model said CHEAP and BUY at 15 to 21 times the last full year's EPS, with all eight variants agreeing, before a drawdown of up to 72%.
- **The short window is why.** Its earnings were those of 2006 and 2007 alone, two good years at 14 to 25 times earnings, so nothing in it said what a bad year looks like: BEAR was flat EPS at the tenth percentile of those multiples.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.92, Ratio B at -0.85 and the EPP gap at -0.84. The adjusted gap has the right sign (+0.43); the proxy composite (-0.54) and BASE growth (-0.74) have the wrong one.
- Over three years 7 of 52 cleared the hurdle and 9 beat SPY (-32.4% to +88.5%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 48 | +23.7% | -30.6% to +140.9% | 20 | 11 | +25.2% | 20 |
| class FAIR, legacy tier BUY (2009-06-05 to 2009-06-12) | 2 | +24.7% | +18.1% to +24.7% | 0 | 0 | +22.9% | 0 |
| class RICH, legacy tier BUY (2009-06-26 to 2009-07-24) | 3 | +3.2% | +3.1% to +9.7% | 0 | 0 | +15.4% | 3 |
| FY08E $1.34 (2009-01-02 to 2009-01-23) | 4 | +97.3% | +85.6% to +108.4% | 4 | 4 | +82.5% | 4 |
| FY09E $1.34 (2009-01-28 to 2009-12-31) | 49 | +4.8% | -30.6% to +140.9% | 16 | 7 | +22.9% | 19 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +97.3% | +85.6% to +108.4% | 4 | 4 | +82.5% | 4 |
| latest print Q4 FY08 (2009-01-28 to 2009-04-24) | 13 | +85.4% | +31.6% to +140.9% | 11 | 7 | +56.7% | 11 |
| latest print Q1 FY09 (2009-04-28 to 2009-07-24) | 13 | +24.7% | +3.1% to +52.2% | 5 | 0 | +26.7% | 8 |
| latest print Q2 FY09 (2009-07-28 to 2009-10-23) | 13 | -8.5% | -14.1% to -2.8% | 0 | 0 | +19.0% | 0 |
| latest print Q3 FY09 (2009-10-27 to 2009-12-31) | 10 | -13.3% | -30.6% to +4.8% | 0 | 0 | +8.1% | 0 |

- **CHEAP held on 20 of 48 dates,** every one of them an entry to 2009-05-29. Of the 22 entries to that day 20 cleared the hurdle; the other two (2009-04-03 and 04-17) returned 31.6% and 32.1%, just under it.
- **No entry after 2009-05-29 cleared the hurdle or beat SPY.** From 2009-07-28 the 23 CHEAP calls returned -30.6% to +4.8% while SPY returned 10% to 38%.
- **RICH held on its 3 dates** (2009-06-26, 07-17 and 07-24: +3.1% to +9.7%). It came from BASE at -39.6% a year, the first quarter's growth taken for a year, not from a high multiple; the CHEAP calls around it did little better.
- The entry price and the EPP gap rank the two-year return at -0.85 and Ratio B at -0.77; the adjusted gap (-0.26) and BASE growth (-0.63) have the wrong sign.
- Over three years none of the 53 dates cleared the hurdle or beat SPY (-31.6% to +50.8%).

## Across 2008-2009

- **The EPP floor split the dates; the tier could not,** since it was BUY on all 105. At or under the floor: 65 dates, median two-year return +32.1%, 32 cleared the hurdle and 28 beat SPY. Above it: 40 dates, median -21.0%, none cleared and 5 beat SPY.
- **The scenarios were too high throughout.** The price two years on landed nearest BEAR on 103 dates and BASE on 2.
- **A low multiple was not enough.** The 23 entries from 2009-07-28 stood at 11 to 14 times 2007's EPS, and 22 of them lost money in two years.
- **The large encoding call would have changed little:** the company's EPS excluding special items moves 5 classes, all in June and July 2009.
- One stock through one crash and recovery: weekly entries overlap, so 105 dates hold far fewer independent observations, and any rule that favours a low price looks good on entries of late 2008.
- Hypotheses to test on other tickers and periods, not to adopt: (1) with a P/E window under about four years, CHEAP says little unless the price is also under the EPP floor; (2) a history without a bad year makes BEAR too mild for a company with recent losses outside its window;
  (3) a FAIR or RICH call that rests on one quarter's growth is about the growth input and not the price.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | -25.5% | -37.5% to -18.0% | 0 | 0 | -21.2% | 0 |
| FY09E $1.34 (2010-01-08 to 2010-01-22) | 3 | -26.6% | -29.9% to -20.0% | 0 | 0 | -12.6% | 0 |
| FY10E $1.28 (2010-01-27 to 2010-12-31) | 49 | -25.5% | -37.5% to -18.0% | 0 | 0 | -22.0% | 0 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | -26.6% | -29.9% to -20.0% | 0 | 0 | -12.6% | 0 |
| latest print Q4 FY09 (2010-01-27 to 2010-04-23) | 13 | -24.9% | -34.5% to -19.9% | 0 | 0 | -12.0% | 0 |
| latest print Q1 FY10 (2010-04-29 to 2010-07-23) | 13 | -24.9% | -30.1% to -18.0% | 0 | 0 | -19.0% | 0 |
| latest print Q2 FY10 (2010-07-29 to 2010-10-29) | 14 | -24.9% | -37.5% to -18.7% | 0 | 0 | -25.4% | 0 |
| latest print Q3 FY10 (2010-11-02 to 2010-12-31) | 9 | -32.7% | -35.9% to -30.1% | 0 | 0 | -31.1% | 0 |

- **CHEAP held on none of 52 dates.** Every entry lost 18% to 37.5% in two years and trailed SPY by 44 to 66 points. BUY stood on all of them.
- **Two things made the calls.** BASE took one quarter's rebound for a year (+41% and +53% on the first half of the year), and the multiple looked low against a window of 2006 and 2007.
- **The profit was at its high.** 2010's $2.25 was not reached again in the range. No date's inputs could show that glass prices would reset at the end of 2011.
- Over three years none of the 52 cleared the hurdle or beat SPY (-33.5% to +1.0%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | -11.6% | -47.2% to +42.4% | 4 | 0 | -26.5% | 4 |
| FY10E $1.28 (2011-01-07 to 2011-01-21) | 3 | -34.2% | -34.6% to -32.3% | 0 | 0 | -33.9% | 0 |
| FY11E $2.25 (2011-01-26 to 2011-12-30) | 49 | -8.9% | -47.2% to +42.4% | 4 | 0 | -23.8% | 4 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | -34.2% | -34.6% to -32.3% | 0 | 0 | -33.9% | 0 |
| latest print Q4 FY10 (2011-01-26 to 2011-04-21) | 13 | -38.0% | -47.2% to -28.9% | 0 | 0 | -41.2% | 0 |
| latest print Q1 FY11 (2011-04-28 to 2011-07-22) | 13 | -15.3% | -29.6% to -6.1% | 0 | 0 | -30.3% | 0 |
| latest print Q2 FY11 (2011-07-28 to 2011-10-21) | 13 | +10.1% | -0.7% to +25.5% | 0 | 0 | -3.0% | 0 |
| latest print Q3 FY11 (2011-10-27 to 2011-12-30) | 10 | +28.5% | +13.7% to +42.4% | 4 | 0 | +4.0% | 4 |

- **CHEAP held on 4 of 52 dates,** the entries of 2011-12-02, 12-16, 12-23 and 12-30 at $13. None beat SPY.
- **The worst entries follow the January release.** On 2011-01-26 the anchor went from $1.28 to $2.25 and the P/E halved. The 13 entries from there to 04-21, at 8.7 to 10.4 times, returned -29% to -47%, the worst of the range.
- **The price ranked the year:** the P/E, the EPP gap and the entry price each rank the two-year return at -0.94, Ratio B at -0.87; the adjusted gap has the right sign (+0.87).
- Over three years 11 of 52 cleared the hurdle and 2 beat SPY.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +68.8% | +30.7% to +102.8% | 51 | 48 | +40.0% | 51 |
| FY11E $2.25 (2012-01-06 to 2012-01-20) | 3 | +35.1% | +33.8% to +36.4% | 3 | 0 | +5.7% | 3 |
| FY12E $1.77 (2012-01-26 to 2012-12-28) | 49 | +69.7% | +30.7% to +102.8% | 48 | 48 | +44.6% | 48 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +35.1% | +33.8% to +36.4% | 3 | 0 | +5.7% | 3 |
| latest print Q4 FY11 (2012-01-26 to 2012-04-20) | 13 | +49.3% | +30.7% to +65.2% | 12 | 12 | +14.4% | 12 |
| latest print Q1 FY12 (2012-04-26 to 2012-07-20) | 13 | +70.9% | +50.1% to +84.1% | 13 | 13 | +34.5% | 13 |
| latest print Q2 FY12 (2012-07-26 to 2012-10-19) | 13 | +74.4% | +37.1% to +102.8% | 13 | 13 | +51.1% | 13 |
| latest print Q3 FY12 (2012-10-25 to 2012-12-28) | 10 | +86.1% | +62.0% to +94.5% | 10 | 10 | +62.9% | 10 |

- **CHEAP held on 51 of 52 dates,** the one miss (2012-02-03, +30.7%) just under the hurdle. 48 also beat SPY. The stock stood at 6 to 8 times 2011's EPS while EPS was falling.
- **The best entries came with the lowest prices:** the entry price ranks the return at -0.88, the P/E at -0.60.
- **The proxy composite and BASE growth had the wrong sign** (-0.58 and -0.56): the best entries came after the weaker quarters.
- Over three years 44 of 52 cleared the hurdle and 46 beat SPY.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-04-05) | 14 | +98.0% | +73.9% to +104.7% | 14 | 14 | +67.2% | 14 |
| class FAIR, legacy tier ACCUMULATE (2013-04-12 to 2013-04-12) | 1 | +74.7% | +74.7% to +74.7% | 1 | 1 | +62.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-19 to 2013-04-19) | 1 | +81.3% | +81.3% to +81.3% | 1 | 1 | +68.2% | 1 |
| class RICH, legacy tier AVOID (2013-04-25 to 2013-12-31) | 25 | +31.8% | +6.4% to +64.0% | 12 | 13 | +38.3% | 12 |
| class FAIR, legacy tier WATCHLIST (2013-07-31 to 2013-10-18) | 12 | +25.7% | +18.3% to +28.5% | 0 | 6 | +42.8% | 12 |
| FY12E $1.77 (2013-01-04 to 2013-01-25) | 4 | +98.0% | +87.0% to +101.3% | 4 | 4 | +68.4% | 4 |
| FY13E $1.15 (2013-01-30 to 2013-04-05) | 10 | +101.4% | +73.9% to +104.7% | 10 | 10 | +67.2% | 10 |
| FY13E $1.09 (2013-04-12 to 2013-12-31) | 39 | +26.6% | +6.4% to +81.3% | 14 | 21 | +41.5% | 25 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-25) | 4 | +98.0% | +87.0% to +101.3% | 4 | 4 | +68.4% | 4 |
| latest print Q4 FY12 (2013-01-30 to 2013-04-19) | 12 | +95.5% | +73.9% to +104.7% | 12 | 12 | +67.2% | 11 |
| latest print Q1 FY13 (2013-04-25 to 2013-07-26) | 14 | +42.5% | +27.3% to +64.0% | 12 | 13 | +43.3% | 1 |
| latest print Q2 FY13 (2013-07-31 to 2013-10-25) | 13 | +25.7% | +6.4% to +28.5% | 0 | 6 | +42.4% | 13 |
| latest print Q3 FY13 (2013-10-31 to 2013-12-31) | 10 | +13.9% | +8.3% to +19.3% | 0 | 0 | +20.6% | 10 |

- **CHEAP held on all 15 dates,** to 2013-04-19 (+74% to +105%).
- **RICH held on 12 of 25 dates.** The first 12, 2013-04-25 to 07-12, cleared the hurdle at +34% to +64%, and 07-19 just beat SPY: the call came from an anchor cut to $1.09 and one quarter of falling sales. The 12 from 2013-07-26 on returned +6% to +27% and held.
- **FAIR held on 12 of its 13 dates.**
- The entry price and the P/E rank the year at -0.87; the adjusted gap has the right sign (+0.59).
- Over three years 27 of 53 cleared the hurdle and 50 beat SPY.

## Across 2010-2013

- **CHEAP carried little information in this range:** 171 dates, 70 held. The same call, with the same tier, stood before a loss of 47% and a gain of 105%.
- **The entry price ranked everything** (-0.93 over the 209 dates). The model's own measures did so within a year and not across years: Ratio B has the wrong sign over the range (+0.22), and so has the adjusted gap (-0.33), because the anchor jumps from $1.28 to $2.25 and back to $1.09.
- **The EPP floor split less than in 2008-2009.** At or under it: 46 dates, median +33.8%, 23 cleared the hurdle and 16 beat SPY. Above it: 163 dates, median +10.5%, 60 cleared and 67 beat. The 22 floor dates of 2011 came with an anchor of $2.25 that the next two years did not repeat.
- **The scenarios landed nearest BEAR on 107 dates, BASE on 76 and BULL on 26.**
- **The large encoding call would have turned every 2013 FAIR and RICH date into CHEAP:** the company's EPS excluding special items moves 38 classes. Those 38 dates returned +6% to +75%, and 13 of them cleared the hurdle.
- One stock through one price reset in one product: weekly entries overlap, so 209 dates hold far fewer independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) a P/E that halves because a record year enters the history is a warning and not a discount; (2) after a rebound quarter against a distorted year-ago base, BASE growth says nothing; (3) RICH from an anchor lowered by an accounting restatement
  or a charge says more about the anchor than about the price.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-04-25) | 16 | +3.8% | -5.4% to +13.6% | 0 | 0 | +1.5% | 16 |
| class FAIR, legacy tier ACCUMULATE (2014-04-29 to 2014-09-26) | 15 | +2.0% | -7.2% to +20.7% | 0 | 6 | -9.5% | 11 |
| class FAIR, legacy tier WATCHLIST (2014-06-20 to 2014-12-26) | 11 | +11.6% | -9.0% to +20.0% | 0 | 4 | -9.0% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2014-10-03 to 2014-10-29) | 5 | +32.3% | +19.0% to +37.5% | 3 | 5 | +7.4% | 5 |
| class CHEAP, legacy tier WATCHLIST (2014-11-07 to 2014-12-12) | 4 | +19.4% | +16.6% to +22.8% | 0 | 4 | +0.2% | 4 |
| FY13E $1.09 (2014-01-10 to 2014-01-24) | 3 | -1.4% | -5.4% to -1.3% | 0 | 0 | +9.5% | 3 |
| FY14E $1.34 (2014-01-29 to 2014-12-26) | 48 | +8.0% | -9.0% to +37.5% | 3 | 19 | -5.5% | 43 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-24) | 3 | -1.4% | -5.4% to -1.3% | 0 | 0 | +9.5% | 3 |
| latest print Q4 FY13 (2014-01-29 to 2014-04-25) | 13 | +4.3% | -0.2% to +13.6% | 0 | 0 | -2.1% | 13 |
| latest print Q1 FY14 (2014-04-29 to 2014-07-25) | 13 | -2.2% | -9.0% to +2.6% | 0 | 0 | -13.3% | 8 |
| latest print Q2 FY14 (2014-07-30 to 2014-10-24) | 13 | +19.1% | +11.6% to +37.5% | 3 | 12 | -5.0% | 13 |
| latest print Q3 FY14 (2014-10-29 to 2014-12-26) | 9 | +19.0% | +10.6% to +22.8% | 0 | 7 | -1.8% | 9 |

- **RICH held on all 16 dates** (to 2014-04-25): -5% to +14%, all behind SPY. The anchor and a flat quarter gave the call.
- **FAIR held on 21 of 26 dates, CHEAP on all 9.** Only three CHEAP entries, 2014-10-10 to 10-24 at $18-19, cleared the hurdle; the other six beat SPY.
- **The model's signals had the right sign here:** the adjusted gap ranks the two-year return at +0.70 and the proxy composite at +0.81.
- Over three years 19 of 51 cleared the hurdle and 50 beat SPY.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2015-01-02 to 2015-12-31) | 23 | +74.2% | +9.4% to +87.9% | 20 | 20 | +54.7% | 3 |
| class FAIR, legacy tier AVOID (2015-01-23 to 2015-01-23) | 1 | +8.1% | +8.1% to +8.1% | 0 | 0 | -9.5% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2015-01-28 to 2015-04-24) | 11 | +22.9% | +14.4% to +26.9% | 0 | 9 | -1.0% | 9 |
| class CHEAP, legacy tier WATCHLIST (2015-02-13 to 2015-02-20) | 2 | +14.9% | +11.0% to +14.9% | 0 | 0 | -10.9% | 0 |
| class RICH, legacy tier AVOID (2015-04-29 to 2015-12-24) | 16 | +54.1% | +40.0% to +80.7% | 16 | 16 | +23.8% | 0 |
| FY14E $1.34 (2015-01-02 to 2015-01-23) | 4 | +9.9% | +8.1% to +11.6% | 0 | 0 | -7.9% | 4 |
| FY15E $1.73 (2015-01-28 to 2015-12-31) | 49 | +64.1% | +11.0% to +87.9% | 36 | 45 | +34.8% | 9 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-23) | 4 | +9.9% | +8.1% to +11.6% | 0 | 0 | -7.9% | 4 |
| latest print Q4 FY14 (2015-01-28 to 2015-04-24) | 13 | +21.2% | +11.0% to +26.9% | 0 | 9 | -2.0% | 9 |
| latest print Q1 FY15 (2015-04-29 to 2015-07-24) | 13 | +47.9% | +40.0% to +77.3% | 13 | 13 | +19.3% | 0 |
| latest print Q2 FY15 (2015-07-29 to 2015-10-23) | 13 | +74.2% | +63.6% to +87.9% | 13 | 13 | +54.8% | 0 |
| latest print Q3 FY15 (2015-10-28 to 2015-12-31) | 10 | +80.7% | +73.3% to +86.0% | 10 | 10 | +56.2% | 0 |

- **CHEAP held on 9 of 13 dates** (2015-01-28 to 04-24), with none over the hurdle (+11% to +27%). It rested on 2014's $1.73 and on growth that the Korean company's sales made.
- **RICH held on none of 16 dates and FAIR on 4 of 24.** Every entry from 2015-04-29 on returned +40% or more, at 10 to 12 times earnings and with falling sales. The FAIR entries of July to October, at the lowest prices, returned most, and FAIR says they should not have.
- **BASE growth and the proxy had the wrong sign** (-0.83 and -0.88), the P/E the right one (-0.93).
- Over three years 27 of 53 cleared the hurdle and 40 beat SPY.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-01-22) | 3 | +109.8% | +103.7% to +112.3% | 3 | 3 | +73.3% | 0 |
| class RICH, legacy tier AVOID (2016-01-27 to 2016-12-30) | 49 | +48.6% | +21.6% to +98.4% | 47 | 49 | +39.6% | 0 |
| FY15E $1.73 (2016-01-08 to 2016-01-22) | 3 | +109.8% | +103.7% to +112.3% | 3 | 3 | +73.3% | 0 |
| FY16E $1 (2016-01-27 to 2016-12-30) | 49 | +48.6% | +21.6% to +98.4% | 47 | 49 | +39.6% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-22) | 3 | +109.8% | +103.7% to +112.3% | 3 | 3 | +73.3% | 0 |
| latest print Q4 FY15 (2016-01-27 to 2016-04-22) | 13 | +58.3% | +35.2% to +98.4% | 13 | 13 | +54.6% | 0 |
| latest print Q1 FY16 (2016-04-27 to 2016-07-22) | 13 | +46.2% | +37.2% to +56.3% | 13 | 13 | +47.2% | 0 |
| latest print Q2 FY16 (2016-07-28 to 2016-10-21) | 13 | +51.5% | +34.7% to +61.6% | 13 | 13 | +31.8% | 0 |
| latest print Q3 FY16 (2016-10-26 to 2016-12-30) | 10 | +38.9% | +21.6% to +52.7% | 8 | 10 | +29.4% | 0 |

- **RICH held on none of 49 dates.** 47 cleared the hurdle and all 49 beat SPY (+22% to +98%). The anchor fell from $1.73 to $1.00 with the January release, and the P/E rose from about 10 to 18 times in a week with little move in price: the reverse of January 2011.
- **FAIR held on none of its 3 dates,** the best entries of the range (+104% to +112%, at $17).
- The class does not depend on the anchor alone: on the company's core figures ($1.40 for 2015, $1.55 for 2016) every date from here to the end of 2017 stays RICH, because the median near 12 times comes from the years of falling glass prices.
- Over three years 29 of 52 cleared the hurdle and 30 beat SPY.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +10.0% | -9.1% to +38.3% | 3 | 15 | +10.2% | 37 |
| FY16E $1 (2017-01-06 to 2017-01-20) | 3 | +26.4% | +24.6% to +29.0% | 0 | 3 | +23.0% | 0 |
| FY17E $1 (2017-01-25 to 2017-12-29) | 49 | +7.8% | -9.1% to +38.3% | 3 | 12 | +9.9% | 37 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-20) | 3 | +26.4% | +24.6% to +29.0% | 0 | 3 | +23.0% | 0 |
| latest print Q4 FY16 (2017-01-25 to 2017-04-21) | 13 | +29.9% | +18.8% to +38.3% | 3 | 12 | +13.8% | 1 |
| latest print Q1 FY17 (2017-04-26 to 2017-07-21) | 13 | +10.7% | +2.0% to +23.4% | 0 | 0 | +9.2% | 13 |
| latest print Q2 FY17 (2017-07-27 to 2017-10-20) | 13 | +2.5% | -2.7% to +19.4% | 0 | 0 | +10.6% | 13 |
| latest print Q3 FY17 (2017-10-25 to 2017-12-29) | 10 | -4.1% | -9.1% to +1.4% | 0 | 0 | -2.1% | 10 |

- **RICH held on 37 of 52 dates.** The first 16, to 2017-04-21 at $25-28, returned +19% to +38%, and one of them held; all 36 from 2017-04-26 on trailed SPY and missed the hurdle (-9% to +23%).
- The entry price and the P/E rank the year at -0.82; the adjusted gap has the right sign (+0.54).
- Over three years none of the 52 cleared the hurdle or beat SPY (-22% to +31%).

## Across 2014-2017

- **The calls held on 96 of 208 dates:** CHEAP 18 of 22, FAIR 25 of 53, RICH 53 of 133. A RICH call was followed by a cleared hurdle on 66 dates, half of them.
- **CHEAP missed most of the gains:** 92 dates cleared the hurdle, 3 of them CHEAP, 23 FAIR and 66 RICH.
- **From 2016-01-27 to 2017-04-21 the RICH call held once in 65 weeks; after that on all 36.** The class did not change in between, and nothing in the model marked the turn except the price.
- **The entry price and BASE growth rank the range at -0.56 and -0.61,** the second with the wrong sign. The adjusted gap says little (-0.13), Ratio B nothing (+0.03).
- **No date was at or under the EPP floor,** which is set by the panic multiples of 2009-2013. The lowest gaps, +6% to +22% from 2015-07-29 to 2016-01-22, came before +64% to +112%.
- **The scenarios landed nearest XBULL on 88 dates, BULL on 60 and BASE on 60.** None landed nearest BEAR.
- **The largest encoding call was right by its label:** without the Korean company's sales the 52 dates of 2014-04-29 to 2015-04-24 would all be RICH. 3 of them cleared the hurdle and 28 beat SPY.
- One stock through one re-rating: weekly entries overlap, so 208 dates hold far fewer independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) a P/E that jumps because a year of hedge losses or charges becomes the anchor is no more a warning than a P/E that halves on a record year is a discount; (2) a window whose multiples come from years of falling prices keeps a stock RICH through
  its whole re-rating; (3) one quarter's growth, taken for a year, is worst when it is negative at a low price; (4) sales bought in a purchase should be looked at apart before a CHEAP call is used.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -1.0% | -30.5% to +30.8% | 0 | 0 | -7.3% | 52 |
| FY17E $1 (2018-01-05 to 2018-01-26) | 4 | -8.7% | -10.2% to -7.5% | 0 | 0 | -10.0% | 4 |
| FY18E $1 (2018-01-31 to 2018-12-28) | 48 | +0.3% | -30.5% to +30.8% | 0 | 0 | -5.1% | 48 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | -8.7% | -10.2% to -7.5% | 0 | 0 | -10.0% | 4 |
| latest print Q4 FY17 (2018-01-31 to 2018-04-20) | 12 | -18.5% | -30.5% to +2.2% | 0 | 0 | +5.0% | 12 |
| latest print Q1 FY18 (2018-04-25 to 2018-07-20) | 13 | -1.7% | -18.9% to +5.2% | 0 | 0 | -2.1% | 13 |
| latest print Q2 FY18 (2018-07-26 to 2018-10-19) | 13 | +1.3% | -8.1% to +17.7% | 0 | 0 | -19.7% | 13 |
| latest print Q3 FY18 (2018-10-24 to 2018-12-28) | 10 | +22.8% | +3.6% to +30.8% | 0 | 0 | -9.9% | 10 |

- **RICH held on all 52 dates.** None cleared the hurdle or beat SPY (-31% to +31%). The entries of March 2018 at $27-30 fell due in the crash of March 2020: -30% on a price that had looked like the year's low.
- The guide of $11 billion, and its raise to $11.3 billion, moved no class, and the company met it. The stock went nowhere for two years all the same.
- Over three years 14 of 52 cleared the hurdle and 11 beat SPY, most of them bought from late March to May.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +35.1% | +11.7% to +57.4% | 33 | 4 | +17.8% | 19 |
| FY18E $1 (2019-01-04 to 2019-01-25) | 4 | +30.5% | +25.3% to +32.2% | 1 | 0 | -3.5% | 3 |
| FY19E $1.13 (2019-01-30 to 2019-12-27) | 48 | +36.2% | +11.7% to +57.4% | 32 | 4 | +19.2% | 16 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +30.5% | +25.3% to +32.2% | 1 | 0 | -3.5% | 3 |
| latest print Q4 FY18 (2019-01-30 to 2019-04-26) | 13 | +25.5% | +11.7% to +42.0% | 5 | 0 | -9.8% | 8 |
| latest print Q1 FY19 (2019-05-01 to 2019-07-26) | 13 | +39.8% | +23.8% to +57.4% | 7 | 4 | +13.5% | 6 |
| latest print Q2 FY19 (2019-07-31 to 2019-10-25) | 13 | +41.9% | +32.4% to +53.6% | 13 | 0 | +37.5% | 0 |
| latest print Q3 FY19 (2019-10-30 to 2019-12-27) | 9 | +36.2% | +23.0% to +41.6% | 7 | 0 | +37.1% | 2 |

- **RICH held on 19 of 52 dates.** 33 cleared the hurdle, 29 of them without beating SPY; 4 dates beat it. The label turns on which test one reads: the stock returned +35% at the middle and SPY more.
- **All 13 dates after the Q2 release cleared the hurdle** (+32% to +54%, at $27-31), after sales had begun to slow; falling growth was no warning.
- Every date first went through a fall of 42% to 49% within its two years.
- Over three years none cleared the hurdle or beat SPY (+2% to +45%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +26.7% | -8.5% to +113.6% | 20 | 23 | +32.7% | 30 |
| FY19E $1.13 (2020-01-03 to 2020-01-24) | 4 | +31.0% | +26.6% to +31.9% | 0 | 0 | +34.6% | 4 |
| FY20E $1.07 (2020-01-30 to 2020-12-31) | 49 | +24.0% | -8.5% to +113.6% | 20 | 23 | +28.7% | 26 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-24) | 4 | +31.0% | +26.6% to +31.9% | 0 | 0 | +34.6% | 4 |
| latest print Q4 FY19 (2020-01-30 to 2020-04-24) | 13 | +69.9% | +50.9% to +113.6% | 13 | 13 | +76.4% | 0 |
| latest print Q1 FY20 (2020-04-29 to 2020-07-24) | 13 | +36.6% | +21.0% to +90.5% | 7 | 10 | +44.9% | 3 |
| latest print Q2 FY20 (2020-07-29 to 2020-10-23) | 13 | +9.6% | -8.5% to +22.4% | 0 | 0 | +13.6% | 13 |
| latest print Q3 FY20 (2020-10-28 to 2020-12-31) | 10 | -1.6% | -6.8% to +8.7% | 0 | 0 | -2.4% | 10 |

- **RICH held on 30 of 53 dates.** None of the 13 from 2020-01-30 to 2020-04-24 held: they returned +51% to +114% and all beat SPY. From 2020-07-17 on every date held.
- **The entry price ranks the year at -0.95.** The best entries, $18-19 on 2020-03-20 and 2020-04-03, stood at 17 times $1.07 and still read RICH, because the median of the window was 12 times.
- The latest quarter's growth was worst (-15%) in the weeks when the stock was cheapest, as in 2009 and 2015.
- Over three years 13 of 53 cleared the hurdle and 21 beat SPY.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -14.3% | -27.0% to +6.6% | 0 | 0 | -14.5% | 52 |
| FY20E $1.07 (2021-01-08 to 2021-01-22) | 3 | +0.8% | +0.7% to +1.3% | 0 | 0 | -7.4% | 3 |
| FY21E $1.07 (2021-01-28 to 2021-12-31) | 49 | -14.6% | -27.0% to +6.6% | 0 | 0 | -15.9% | 49 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-22) | 3 | +0.8% | +0.7% to +1.3% | 0 | 0 | -7.4% | 3 |
| latest print Q4 FY20 (2021-01-28 to 2021-04-23) | 13 | -13.3% | -22.9% to +6.6% | 0 | 0 | -16.3% | 13 |
| latest print Q1 FY21 (2021-04-28 to 2021-07-23) | 13 | -19.1% | -27.0% to -1.9% | 0 | 0 | -22.7% | 13 |
| latest print Q2 FY21 (2021-07-28 to 2021-10-22) | 13 | -13.9% | -23.3% to -11.3% | 0 | 0 | -14.5% | 13 |
| latest print Q3 FY21 (2021-10-27 to 2021-12-31) | 10 | -16.8% | -24.3% to -11.0% | 0 | 0 | -13.3% | 10 |

- **RICH held on all 52 dates.** The median two-year return is -14% (-27% to +7%). Guides of +17% to +35% growth did not help: BASE growth was +28% to +40% at the peak of $46.
- Over three years none cleared the hurdle; 8 beat SPY, all of them bought from 2021-10-27 on.

## Across 2018-2021

- **The calls held on 153 of 209 dates,** all of them RICH. The 56 misses all lie between 2019-01-25 and 2020-07-10; the 77 dates after that all held.
- **One class cannot be told from its base rate.** 153 of 209 is how often this stock, bought in any week, missed the hurdle and trailed SPY. The label shows nothing about skill, here or in the RICH run since January 2016.
- **The price did the ranking, not the class:** P/E ranks the two-year return at -0.77, the entry price at -0.64, the gap to the EPP floor at -0.46, the adjusted gap at -0.04.
- **BASE growth has the wrong sign again** (-0.38 on 209 dates, after -0.61 in 2014-2017).
- **The scenarios landed nearest BULL on 91 dates, XBULL on 74 and BASE on 44.** None landed nearest BEAR.
- **The other readings find the crash and then fail in 2021.** On the last four quarters' core EPS 35 dates would be CHEAP. The 6 of the 2020 crash (2020-03-20 to 04-24) all cleared the hurdle; none of the 29 from 2021-06-18 on did, as core earnings
  neared their peak. The 23 it calls FAIR did well (+45%, 19 cleared).
  With a five-year window 10 dates are CHEAP (median -10%, 2 cleared); with a three-year one 26 (+45%, 13 cleared).
- **2016 kept at $3.23** would call 24 dates of 2018 CHEAP; 1 cleared the hurdle and none beat SPY.
- One stock through one cycle: weekly entries overlap, so 209 dates hold far fewer independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) where a stock has had one class for years, its P/E percentile within that stretch may say more than the class; (2) a crash that takes a RICH stock to the 60th percentile of its own range may matter more than the label; (3) peak-year core earnings make
  a stock look cheap at the wrong time; (4) a strong sales guide at a high multiple is no reason to expect a return.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 45 | +17.4% | -18.5% to +62.5% | 18 | 0 | -7.7% | 27 |
| class FAIR, legacy tier WATCHLIST (2022-04-14 to 2022-09-30) | 7 | +28.5% | -0.1% to +63.3% | 2 | 0 | -1.5% | 3 |
| FY21E $1.07 (2022-01-07 to 2022-01-21) | 3 | -11.6% | -13.7% to -6.9% | 0 | 0 | -13.6% | 3 |
| FY22E $1.28 (2022-01-27 to 2022-12-30) | 49 | +28.1% | -18.5% to +63.3% | 20 | 0 | -4.5% | 27 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-21) | 3 | -11.6% | -13.7% to -6.9% | 0 | 0 | -13.6% | 3 |
| latest print Q4 FY21 (2022-01-27 to 2022-04-22) | 13 | -9.2% | -18.5% to +0.9% | 0 | 0 | -17.8% | 11 |
| latest print Q1 FY22 (2022-04-27 to 2022-07-22) | 13 | +17.4% | -7.0% to +44.5% | 3 | 0 | -4.9% | 9 |
| latest print Q2 FY22 (2022-07-27 to 2022-10-21) | 13 | +33.0% | +10.6% to +63.3% | 7 | 0 | +1.0% | 7 |
| latest print Q3 FY22 (2022-10-26 to 2022-12-30) | 10 | +51.4% | +43.6% to +56.7% | 10 | 0 | +11.0% | 0 |

- **RICH held on 27 of 45 dates, FAIR on 3 of 7.** Every RICH call to 2022-06-10 held (-18% to +17%); the 10 from the Q3 release on all missed, at +44% to +57%. Nothing bought in the year beat SPY.
- **The guides led the wrong way.** They fell from +10% to -4% over the year while the entries got better: BASE growth ranks the two-year return at -0.80, the entry price and the P/E at -0.87.
- Over three years 32 of 52 cleared the hurdle and 40 beat SPY, on the rise of 2025.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-09-22) | 38 | +57.4% | +21.1% to +160.7% | 35 | 28 | +36.2% | 3 |
| class FAIR, legacy tier WATCHLIST (2023-09-29 to 2023-12-29) | 11 | +199.6% | +170.8% to +221.3% | 11 | 11 | +102.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2023-10-20 to 2023-11-10) | 3 | +228.0% | +222.1% to +234.8% | 3 | 3 | +105.6% | 3 |
| FY22E $1.28 (2023-01-06 to 2023-01-27) | 4 | +43.0% | +35.3% to +45.3% | 4 | 0 | +11.3% | 0 |
| FY23E $1.54 (2023-02-01 to 2023-12-29) | 48 | +67.4% | +21.1% to +234.8% | 45 | 42 | +43.8% | 6 |
| latest print Q3 FY22 (2023-01-06 to 2023-01-27) | 4 | +43.0% | +35.3% to +45.3% | 4 | 0 | +11.3% | 0 |
| latest print Q4 FY22 (2023-02-01 to 2023-04-21) | 12 | +49.6% | +21.1% to +58.7% | 9 | 6 | +25.8% | 3 |
| latest print Q1 FY23 (2023-04-26 to 2023-07-21) | 13 | +59.6% | +44.0% to +69.0% | 13 | 13 | +39.3% | 0 |
| latest print Q2 FY23 (2023-07-26 to 2023-10-20) | 13 | +137.1% | +67.4% to +222.1% | 13 | 13 | +59.7% | 1 |
| latest print Q3 FY23 (2023-10-25 to 2023-12-29) | 10 | +200.9% | +192.5% to +234.8% | 10 | 10 | +104.1% | 2 |

- **RICH held on 3 of 38 dates and FAIR on none of 11.** 49 of the 52 entries cleared the hurdle and 42 beat SPY. The three RICH calls that held are those of April 2023 ($34-35), which fell due in the drop of April 2025.
- **CHEAP held on its 3 dates** (2023-10-20, 10-25 and 11-10: +222% to +235%), the lowest prices of the range at $27-28. The price stood at the EPP floor, the only time after 2013.
- **The adjusted gap had the right sign within the year** (+0.88), and so did Ratio B, the price and the P/E (-0.86 each).
- RICH came from BASE at -6% to +2% a year: one quarter's falling guide, at a P/E under its own median.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2024-01-05 to 2024-08-09) | 4 | +216.8% | +194.5% to +336.7% | 4 | 4 | +110.5% | 0 |
| class RICH, legacy tier WATCHLIST (2024-01-26 to 2024-01-26) | 1 | +214.9% | +214.9% to +214.9% | 1 | 1 | +110.1% | 0 |
| class RICH, legacy tier AVOID (2024-01-31 to 2024-12-20) | 46 | +296.8% | +99.1% to +474.7% | 46 | 46 | +185.0% | 0 |
| FY23E $1.54 (2024-01-05 to 2024-01-26) | 4 | +214.9% | +194.5% to +216.8% | 4 | 4 | +110.1% | 0 |
| FY24E $1.54 (2024-01-31 to 2024-12-20) | 47 | +296.8% | +99.1% to +474.7% | 47 | 47 | +185.0% | 0 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-26) | 4 | +214.9% | +194.5% to +216.8% | 4 | 4 | +110.1% | 0 |
| latest print Q4 FY23 (2024-01-31 to 2024-04-26) | 13 | +325.3% | +224.7% to +468.6% | 13 | 13 | +132.2% | 0 |
| latest print Q1 FY24 (2024-05-01 to 2024-07-26) | 13 | +392.2% | +247.5% to +474.7% | 13 | 13 | +171.6% | 0 |
| latest print Q2 FY24 (2024-07-31 to 2024-10-25) | 13 | +260.7% | +172.3% to +336.7% | 13 | 13 | +206.5% | 0 |
| latest print Q3 FY24 (2024-10-30 to 2024-12-20) | 8 | +132.4% | +99.1% to +161.3% | 8 | 8 | +195.8% | 0 |

- **No call held.** All 47 RICH and all 4 FAIR dates were followed by +99% to +475%, over the hurdle and over SPY every time. The best entry is 2024-06-28 at $39, RICH and AVOID.
- **The company's words were there and the class did not read them:** a growth plan in January, a raised guide in July, demand for fiber in AI data centers. BASE rose from -2% to +20% a year over 2024, but the price rose with it.
- Every date from 2024-07-19 on went through a fall of 39% to 63% within its two years.

## 2025 and 2026: open windows

No date from 2024-12-27 on has a two-year result. Over one year the 52 dates of 2024-12-27 to 2025-12-19 returned +17% to +329% and all beat SPY: CHEAP 4 (median +300%), FAIR 4 (+190%), RICH 44 (+118%). The four CHEAP dates (2025-04-04 to 04-25, at $39-44) carried the only BUY and ACCUMULATE tiers of the range.
The 52 dates after 2025-12-19 have at most six months behind them. The stock closed at $111.62 on the last date, 2026-12-18 (RICH, AVOID), after $221 at the highest weekly close of 2026.

## Across 2022-2026

- **The calls held on 36 of the 155 scored dates:** RICH 30 of 130, FAIR 3 of 22, CHEAP 3 of 3. 120 dates cleared the hurdle and 93 beat SPY.
- **RICH missed the whole re-rating,** as in 2016. From 2023-04-26 on no RICH call held. The class came from a flat or falling next-quarter guide in 2023 and 2024 and from a high multiple of 2022's EPS after that.
- **The range did not hang on 2023 and 2024 being out.** With both years kept at $0.68 and $0.58 the scored classes are nearly the same (RICH 131, FAIR 21, CHEAP 3), and the four CHEAP dates of April 2025 are lost.
- **Core earnings would have done better, at a price.** On the last four quarters' core EPS 78 dates of the range are RICH instead of 226, and 79 scored ones are CHEAP (46 cleared, 27 beat SPY, median +43%). In 2018-2021 the same reading was CHEAP at the peak, and none of those 29 dates cleared.
- **A five-year window** makes 64 scored dates CHEAP: median +111%, 55 cleared, 49 beat SPY.
- **Rankings:** P/E -0.45 and the gap to the floor -0.43 over the 155 dates, the entry price -0.13, the adjusted gap +0.05. BASE growth has the wrong sign again (-0.21).
- **The scenarios landed nearest XBULL on 82 dates, BULL on 41 and BASE on 32.** None landed nearest BEAR.
- One stock through one re-rating: weekly entries overlap, so 155 dates hold far fewer independent observations.
- Hypotheses to test on other tickers and periods, not to adopt: (1) RICH at a P/E under its own median, from a falling next-quarter guide alone, is a weak call; (2) when several years leave the history as distorted, the class says little about the business; (3) a raised guide after a year of falling ones may matter more than the
  growth it states.

## Across 2008-2026

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 296 | 133 (45%) | 50% | +9.7% | -11.3 | 40% |
| FAIR | 90 | 40 (44%) | 37% | +28.1% | +5.1 | 61% |
| RICH | 500 | 251 (50%) | 50% | +28.7% | -8.0 | 39% |
| All | 886 | 424 (48%) |  | +25.0% | -6.8 | 41% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 8.04-27.50 | 52/0/0 | -15.4% | -3.5 | 12 | 22 of 52 |
| 2009 | 9.70-19.31 | 48/2/3 | +18.1% | -24.0 | 20 | 23 of 53 |
| 2010 | 15.98-20.84 | 52/0/0 | -25.5% | -51.2 | 0 | 0 of 52 |
| 2011 | 12.35-23.37 | 52/0/0 | -12.6% | -44.0 | 4 | 4 of 52 |
| 2012 | 10.90-14.42 | 52/0/0 | +67.0% | +19.8 | 51 | 51 of 52 |
| 2013 | 12.00-17.82 | 15/13/25 | +37.0% | +6.9 | 28 | 39 of 53 |
| 2014 | 17.16-23.32 | 9/26/16 | +5.7% | -6.3 | 3 | 46 of 51 |
| 2015 | 16.57-25.00 | 13/24/16 | +58.1% | +37.1 | 36 | 13 of 53 |
| 2016 | 16.87-24.77 | 0/3/49 | +49.2% | +14.5 | 50 | 0 of 52 |
| 2017 | 24.52-32.38 | 0/0/52 | +9.2% | -15.2 | 3 | 37 of 52 |
| 2018 | 26.55-35.92 | 0/0/52 | -1.1% | -22.0 | 0 | 52 of 52 |
| 2019 | 27.45-35.01 | 0/0/52 | +35.1% | -15.3 | 33 | 19 of 52 |
| 2020 | 17.91-37.95 | 0/0/53 | +26.7% | -7.6 | 20 | 30 of 53 |
| 2021 | 35.39-46.25 | 0/0/52 | -14.3% | -16.8 | 0 | 52 of 52 |
| 2022 | 29.02-42.19 | 0/7/45 | +21.9% | -16.9 | 20 | 30 of 52 |
| 2023 | 26.78-36.80 | 3/11/38 | +63.5% | +21.1 | 49 | 6 of 52 |
| 2024 | 30.44-49.56 | 0/4/47 | +285.2% | +249.6 | 51 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 275 | -2.4% | -17.9 | 35% |
| tier ACCUMULATE | 33 | +19.1% | +2.9 | 67% |
| tier WATCHLIST | 81 | +64.1% | +40.9 | 69% |
| tier AVOID | 497 | +28.8% | -7.8 | 39% |
| price below the EPP floor | 114 | +33.0% | -12.7 | 41% |
| price above the EPP floor | 772 | +22.9% | -6.2 | 41% |
| CHEAP on the highest EPS of the history | 155 | -7.2% | -20.3 | 21% |
| CHEAP on a lower EPS | 141 | +30.2% | +7.3 | 60% |
| label holds in every robustness variant | 638 | +13.7% | -12.3 | 33% |
| label changes in some variant | 248 | +45.6% | +12.9 | 64% |

- **Over 17 years of entries the calls were a coin toss:** 424 of 886 held (48%). CHEAP was right 45% of the time, where CHEAP on every date would have been right 50%; RICH 50% against 50%; FAIR 44% against 37%.
- **The class followed the wrong half of the cycle twice.** CHEAP stood on every date of 2010 and 2011, before losses, and RICH on almost every date from 2016 on, through the gains of 2016, 2019 and 2023-2024. It was right in 2012, 2018 and 2021, when one label ran through a whole year that suited it.
- **BUY is the weakest tier by result:** 275 scored dates, median -2%, 35% beat SPY. WATCHLIST did best (81 dates, +64%, 69% beat SPY). AVOID did as well as the average date (+29%, 39%).
- **CHEAP on peak earnings was the trap:** when the EPS in use was the highest of the history, 155 CHEAP dates had a median of -7% and 21% beat SPY; on a lower EPS, 141 dates had +30% and 60%. ACCUMULATE and CHEAP on a lower EPS are the only cheap calls with an edge here.
- **A class that holds in every robustness variant was no better** (638 dates, +14%, 33% beat SPY) than one that changes in some variant (248 dates, +46%, 64%). Agreement among the variants mostly means one extreme input.
- **Within a year price ranks, across years it does not.** The entry price has the right sign in 16 of 17 years but -0.11 over all dates; the P/E percentile 15 of 17 and -0.26; the EPP gap 16 of 17 and -0.23. The proxy composite has the wrong sign over all dates (-0.54) and in 10 years: the quarter's figures were best before the worst returns.
- **The EPP floor did not separate the dates overall** (below it +33% and 41% beat SPY, above it +23% and 41%). It worked in 2008, 2012, 2013 and 2023, failed in 2010 and 2011, and mostly failed in 2009.
- **Why this stock is hard for the method:** its reported EPS moves with taxes, hedges and impairments, so six of eighteen years (2008, 2016, 2017, 2020, 2023, 2024) are out and the anchor is up to three years old; and the price followed changes in display prices and fiber demand that no figure of the last full year shows.
- **Hypotheses for the live model, to test on other tickers first, never to fold into this archive:** (1) treat CHEAP on record EPS as a warning, not a signal; (2) trust the price against its own last year or two more than the class; (3) do not take one quarter's guide as a growth rate for years, in either direction; (4) where the
  company's core figure and GAAP differ by a third or more for years, show both classes side by side.
