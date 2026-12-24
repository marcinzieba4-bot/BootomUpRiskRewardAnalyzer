# TDG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 TDG weekly dates from 2008-01-04 to 2009-12-31, all TransDigm Group Incorporated (NYSE: TDG). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (6615a1a91, 8f44b3c79, b7b4f087b, 901716ee3, 9456beb96), on 2026-12-23. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1; then CYCLICAL, risk 2) was first seen there. Every date has its
6-month, 1-, 2- and 3-year horizons, with the dividends paid in each (the $7.65 special dividend falls inside the two years of the 93 dates to 2009-10-09). The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/tdg/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +71.7% | +25.2% to +174.2% | 50 | 52 | +32.0% | 52 |
| FY08E $2.32 (2008-01-04 to 2008-05-02) | 18 | +52.5% | +25.2% to +71.0% | 16 | 18 | +7.5% | 18 |
| FY08E $2.59 (2008-05-07 to 2008-08-01) | 13 | +64.8% | +36.8% to +86.3% | 13 | 13 | +30.4% | 13 |
| FY08E $2.61 (2008-08-06 to 2008-11-14) | 15 | +100.5% | +73.7% to +168.3% | 15 | 15 | +46.5% | 15 |
| FY09E $2.83 (2008-11-21 to 2008-12-26) | 6 | +148.7% | +116.1% to +174.2% | 6 | 6 | +76.6% | 6 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-01) | 5 | +41.6% | +25.2% to +45.5% | 3 | 5 | -4.6% | 5 |
| latest print Q1 FY08 (2008-02-08 to 2008-05-02) | 13 | +60.2% | +37.5% to +71.0% | 13 | 13 | +12.7% | 13 |
| latest print Q2 FY08 (2008-05-07 to 2008-08-01) | 13 | +64.8% | +36.8% to +86.3% | 13 | 13 | +30.4% | 13 |
| latest print Q3 FY08 (2008-08-06 to 2008-11-14) | 15 | +100.5% | +73.7% to +168.3% | 15 | 15 | +46.5% | 15 |
| latest print Q4 FY08 (2008-11-21 to 2008-12-26) | 6 | +148.7% | +116.1% to +174.2% | 6 | 6 | +76.6% | 6 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +80.0% to +285.9%
1-year total returns: -26.6% to 83.4%. 2-year return less SPY: 41.6 to 124.3 points.
Deepest fall inside the two years: -46.8% to -22.9%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-13) | 42 | +147.6% | +99.4% to +191.9% | 42 | 42 | +84.8% | 42 |
| class FAIR, legacy tier BUY (2009-09-18 to 2009-10-09) | 4 | +93.2% | +80.7% to +107.3% | 4 | 4 | +64.9% | 0 |
| class RICH, legacy tier BUY (2009-11-20 to 2009-11-27) | 2 | +121.4% | +111.7% to +121.4% | 2 | 2 | +94.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-12-04 to 2009-12-31) | 5 | +104.3% | +101.5% to +109.9% | 5 | 5 | +80.3% | 0 |
| FY09E $2.83 (2009-01-02 to 2009-01-30) | 5 | +155.6% | +138.1% to +157.4% | 5 | 5 | +74.5% | 5 |
| FY09E $3.04 (2009-02-04 to 2009-05-01) | 13 | +157.4% | +124.4% to +191.9% | 13 | 13 | +89.1% | 13 |
| FY09E $3.07 (2009-05-06 to 2009-07-31) | 13 | +153.3% | +119.3% to +175.4% | 13 | 13 | +90.3% | 13 |
| FY09E $3.21 (2009-08-05 to 2009-11-13) | 15 | +111.2% | +80.7% to +140.7% | 15 | 15 | +74.5% | 11 |
| FY10E $2.38 (2009-11-20 to 2009-12-31) | 7 | +106.3% | +101.5% to +121.4% | 7 | 7 | +80.4% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-30) | 5 | +155.6% | +138.1% to +157.4% | 5 | 5 | +74.5% | 5 |
| latest print Q1 FY09 (2009-02-04 to 2009-05-01) | 13 | +157.4% | +124.4% to +191.9% | 13 | 13 | +89.1% | 13 |
| latest print Q2 FY09 (2009-05-06 to 2009-07-31) | 13 | +153.3% | +119.3% to +175.4% | 13 | 13 | +90.3% | 13 |
| latest print Q3 FY09 (2009-08-05 to 2009-11-13) | 15 | +111.2% | +80.7% to +140.7% | 15 | 15 | +74.5% | 11 |
| latest print Q4 FY09 (2009-11-20 to 2009-12-31) | 7 | +106.3% | +101.5% to +121.4% | 7 | 7 | +80.4% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +193.8% to +286.4%
1-year total returns: 40.1% to 95.5%. 2-year return less SPY: 58.1 to 122.0 points.
Deepest fall inside the two years: -22.9% to -21.4%.

## What the labels suggest (hypotheses only)

- **Every date worked, so the class could hardly fail.** All 105 beat SPY over two years (by 42 to 124 points) and 103 cleared the hurdle; 2008-01-04 and 2008-02-01 (+25% and +30%) missed it. CHEAP held on all 94 dates,
  and FAIR and RICH on none of the 11. A stock that always rises rewards any call to buy: this is no evidence that the method picked it.
- **The seven RICH dates were the clearest miss** (+102% to +121%). They came in one week, when the $2.38 GAAP guide replaced $3.21. The fall was interest and one-time costs from the special dividend,
  not weaker business (EBITDA As Defined was guided up). With the company's adjusted range as the anchor the same dates read FAIR or CHEAP. The tier never fell below ACCUMULATE.
- **The multiple ordered the dates better than the class did.** The rank correlation with the two-year return is -0.85 for the P/E on the year's guide, -0.69 for the gap to the panic floor, -0.51 for the price alone, 0.28 for the
  proxy composite. At or under the floor (19 dates) the median return was +157%; up to 20% above it (46) +130%; 20-40% above (30) +62%; more than 40% above (10) +104%, where the late-2009 dates break the order.
- **Slowing sales did not warn.** Organic growth (-0.40) and net sales growth (-0.57) ranked the dates backwards, while the two margins (0.55 and 0.56) and a falling interest burden ranked them the right way: sales fell
  in fiscal 2009 organically while the EBITDA As Defined margin rose from 46.7% to 49.2%. These are a few quarters seen many times.
- **The fall still hurt first.** From early 2008 the price fell as much as 47%, and the average price of months 12-24 was below the entry price on three of the first five dates.

**What could be used from this, once tested elsewhere:** when a guide drops because of a financing choice, compare the class on the old and the new EPS before reading RICH; and the P/E on guided earnings may order entry dates
better than the class. Both are observations on one stock through one crash and recovery, chosen from today's list of survivors, with overlapping two-year windows (effectively two independent observations). They are not evidence for a rule.

---

# 2010-2013 (209 dates, hindsight)

The same reading for the 209 dates from 2010-01-08 to 2013-12-31. Scored on 2026-12-23, only after the build, the validation outputs, the README part and the firewall result were committed and pushed (8cf6b07ed, 6b7226091, 5bf8a06ab,
83a623853). The session had not opened the 2008-2009 outcomes or this file before then. Every date has all four horizons. Dividends paid are in each return: the $12.85 and $22.00 special dividends fall inside the two years of most dates. The tables come from
`findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-11-12) | 20 | +125.7% | +88.0% to +134.8% | 20 | 20 | +78.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2010-01-15 to 2010-08-27) | 22 | +135.2% | +93.6% to +150.6% | 22 | 22 | +88.5% | 0 |
| class RICH, legacy tier BUY (2010-06-04 to 2010-07-16) | 3 | +158.7% | +144.0% to +162.6% | 3 | 3 | +106.1% | 0 |
| class RICH, legacy tier AVOID (2010-11-17 to 2010-12-31) | 7 | +105.3% | +97.0% to +111.2% | 7 | 7 | +75.8% | 0 |
| FY10E $2.38 (2010-01-08 to 2010-02-05) | 5 | +97.9% | +88.0% to +126.5% | 5 | 5 | +76.9% | 0 |
| FY10E $2.22 (2010-02-11 to 2010-05-07) | 13 | +119.3% | +109.7% to +150.6% | 13 | 13 | +75.3% | 0 |
| FY10E $2.3 (2010-05-11 to 2010-08-06) | 13 | +138.0% | +121.0% to +162.6% | 13 | 13 | +95.5% | 0 |
| FY10E $2.42 (2010-08-11 to 2010-11-12) | 14 | +128.6% | +121.7% to +141.6% | 14 | 14 | +83.0% | 0 |
| FY11E $2.52 (2010-11-17 to 2010-12-10) | 4 | +110.5% | +102.9% to +111.2% | 4 | 4 | +77.2% | 0 |
| FY11E $2.37 (2010-12-17 to 2010-12-31) | 3 | +102.6% | +97.0% to +105.3% | 3 | 3 | +73.9% | 0 |
| latest print Q4 FY09 (2010-01-08 to 2010-02-05) | 5 | +97.9% | +88.0% to +126.5% | 5 | 5 | +76.9% | 0 |
| latest print Q1 FY10 (2010-02-11 to 2010-05-07) | 13 | +119.3% | +109.7% to +150.6% | 13 | 13 | +75.3% | 0 |
| latest print Q2 FY10 (2010-05-11 to 2010-08-06) | 13 | +138.0% | +121.0% to +162.6% | 13 | 13 | +95.5% | 0 |
| latest print Q3 FY10 (2010-08-11 to 2010-11-12) | 14 | +128.6% | +121.7% to +141.6% | 14 | 14 | +83.0% | 0 |
| latest print Q4 FY10 (2010-11-17 to 2010-12-31) | 7 | +105.3% | +97.0% to +111.2% | 7 | 7 | +75.8% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +164.8% to +247.3%
1-year total returns: +30.3% to +85.7%. 2-year return less SPY: 72.3 to 126.9 points.
Deepest fall inside the two years: -21.4% to -21.4%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-11-11) | 24 | +94.1% | +79.9% to +106.8% | 24 | 24 | +62.9% | 0 |
| class RICH, legacy tier WATCHLIST (2011-05-11 to 2011-11-04) | 18 | +99.0% | +92.2% to +123.5% | 18 | 18 | +65.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-08-10 to 2011-12-23) | 4 | +97.5% | +94.8% to +122.3% | 4 | 4 | +49.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-09-30 to 2011-10-07) | 2 | +112.5% | +110.9% to +112.5% | 2 | 2 | +75.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-11-18 to 2011-12-30) | 3 | +99.1% | +92.7% to +103.3% | 3 | 3 | +51.9% | 3 |
| class CHEAP, legacy tier BUY (2011-11-25 to 2011-11-25) | 1 | +104.4% | +104.4% to +104.4% | 1 | 1 | +57.5% | 1 |
| FY11E $2.37 (2011-01-07 to 2011-02-04) | 5 | +93.9% | +90.0% to +98.4% | 5 | 5 | +65.9% | 0 |
| FY11E $2.27 (2011-02-08 to 2011-05-06) | 13 | +96.2% | +87.0% to +106.8% | 13 | 13 | +62.9% | 0 |
| FY11E $2.83 (2011-05-11 to 2011-08-05) | 13 | +97.5% | +79.9% to +123.5% | 13 | 13 | +65.3% | 0 |
| FY11E $3.02 (2011-08-10 to 2011-11-11) | 14 | +99.9% | +85.9% to +122.3% | 14 | 14 | +63.6% | 0 |
| FY12E $5.11 (2011-11-18 to 2011-12-30) | 7 | +97.5% | +92.7% to +104.4% | 7 | 7 | +51.1% | 4 |
| latest print Q4 FY10 (2011-01-07 to 2011-02-04) | 5 | +93.9% | +90.0% to +98.4% | 5 | 5 | +65.9% | 0 |
| latest print Q1 FY11 (2011-02-08 to 2011-05-06) | 13 | +96.2% | +87.0% to +106.8% | 13 | 13 | +62.9% | 0 |
| latest print Q2 FY11 (2011-05-11 to 2011-08-05) | 13 | +97.5% | +79.9% to +123.5% | 13 | 13 | +65.3% | 0 |
| latest print Q3 FY11 (2011-08-10 to 2011-11-11) | 14 | +99.9% | +85.9% to +122.3% | 14 | 14 | +63.6% | 0 |
| latest print Q4 FY11 (2011-11-18 to 2011-12-30) | 7 | +97.5% | +92.7% to +104.4% | 7 | 7 | +51.1% | 4 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +140.2% to +199.0%
1-year total returns: +25.0% to +81.2%. 2-year return less SPY: 40.5 to 83.3 points.
Deepest fall inside the two years: -21.4% to -16.8%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2012-01-06 to 2012-11-09) | 12 | +74.2% | +69.2% to +114.4% | 12 | 12 | +23.7% | 12 |
| class FAIR, legacy tier ACCUMULATE (2012-01-13 to 2012-12-14) | 11 | +73.1% | +58.4% to +107.3% | 11 | 11 | +18.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-02-03 to 2012-05-04) | 4 | +76.6% | +65.3% to +85.3% | 4 | 4 | +27.1% | 0 |
| class CHEAP, legacy tier WATCHLIST (2012-02-08 to 2012-04-13) | 10 | +85.3% | +78.6% to +89.4% | 10 | 10 | +32.7% | 10 |
| class CHEAP, legacy tier BUY (2012-05-09 to 2012-10-26) | 11 | +83.7% | +69.7% to +89.1% | 11 | 11 | +29.5% | 11 |
| class RICH, legacy tier WATCHLIST (2012-11-23 to 2012-12-28) | 4 | +81.2% | +80.0% to +85.7% | 4 | 4 | +33.4% | 0 |
| FY12E $5.11 (2012-01-06 to 2012-02-03) | 5 | +101.7% | +85.3% to +114.4% | 5 | 5 | +50.4% | 2 |
| FY12E $5.32 (2012-02-08 to 2012-05-04) | 13 | +82.0% | +65.3% to +89.4% | 13 | 13 | +31.4% | 10 |
| FY12E $5.64 (2012-05-09 to 2012-08-03) | 13 | +81.2% | +69.2% to +89.1% | 13 | 13 | +26.8% | 13 |
| FY12E $5.93 (2012-08-08 to 2012-11-09) | 14 | +71.6% | +58.4% to +86.5% | 14 | 14 | +19.7% | 8 |
| FY13E $5.66 (2012-11-16 to 2012-12-28) | 7 | +85.7% | +80.0% to +90.5% | 7 | 7 | +35.5% | 0 |
| latest print Q4 FY11 (2012-01-06 to 2012-02-03) | 5 | +101.7% | +85.3% to +114.4% | 5 | 5 | +50.4% | 2 |
| latest print Q1 FY12 (2012-02-08 to 2012-05-04) | 13 | +82.0% | +65.3% to +89.4% | 13 | 13 | +31.4% | 10 |
| latest print Q2 FY12 (2012-05-09 to 2012-08-03) | 13 | +81.2% | +69.2% to +89.1% | 13 | 13 | +26.8% | 13 |
| latest print Q3 FY12 (2012-08-08 to 2012-11-09) | 14 | +71.6% | +58.4% to +86.5% | 14 | 14 | +19.7% | 8 |
| latest print Q4 FY12 (2012-11-16 to 2012-12-28) | 7 | +85.7% | +80.0% to +90.5% | 7 | 7 | +35.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +85.7% to +171.6%
1-year total returns: +16.8% to +58.3%. 2-year return less SPY: 18.3 to 70.3 points.
Deepest fall inside the two years: -16.9% to -16.9%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-12-31) | 41 | +77.8% | +53.0% to +86.9% | 41 | 41 | +32.9% | 0 |
| class RICH, legacy tier AVOID (2013-06-21 to 2013-07-05) | 3 | +73.9% | +71.2% to +76.2% | 3 | 3 | +27.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-08-16 to 2013-09-06) | 3 | +91.2% | +82.1% to +95.6% | 3 | 3 | +52.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-08-23 to 2013-10-18) | 6 | +79.5% | +72.2% to +83.2% | 6 | 6 | +52.3% | 0 |
| FY13E $5.66 (2013-01-04 to 2013-02-01) | 5 | +84.3% | +74.5% to +85.1% | 5 | 5 | +32.0% | 0 |
| FY13E $5.72 (2013-02-05 to 2013-05-03) | 13 | +80.7% | +73.2% to +85.8% | 13 | 13 | +29.1% | 0 |
| FY13E $5.4 (2013-05-08 to 2013-08-02) | 13 | +81.1% | +69.9% to +86.9% | 13 | 13 | +32.8% | 0 |
| FY13E $5.97 (2013-08-07 to 2013-11-08) | 14 | +79.5% | +65.9% to +95.6% | 14 | 14 | +51.7% | 0 |
| FY14E $6.32 (2013-11-15 to 2013-12-31) | 8 | +67.5% | +53.0% to +75.9% | 8 | 8 | +41.1% | 0 |
| latest print Q4 FY12 (2013-01-04 to 2013-02-01) | 5 | +84.3% | +74.5% to +85.1% | 5 | 5 | +32.0% | 0 |
| latest print Q1 FY13 (2013-02-05 to 2013-05-03) | 13 | +80.7% | +73.2% to +85.8% | 13 | 13 | +29.1% | 0 |
| latest print Q2 FY13 (2013-05-08 to 2013-08-02) | 13 | +81.1% | +69.9% to +86.9% | 13 | 13 | +32.8% | 0 |
| latest print Q3 FY13 (2013-08-07 to 2013-11-08) | 14 | +79.5% | +65.9% to +95.6% | 14 | 14 | +51.7% | 0 |
| latest print Q4 FY13 (2013-11-15 to 2013-12-31) | 8 | +67.5% | +53.0% to +75.9% | 8 | 8 | +41.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +68.4% to +128.2%
1-year total returns: +27.8% to +55.5%. 2-year return less SPY: 29.2 to 64.8 points.
Deepest fall inside the two years: -16.9% to -16.1%.

Where the two-year price landed among each model's scenarios: XBULL 82, BULL 99, BASE 28, BEAR 0.

## What the labels suggest (hypotheses only)

- **RICH was wrong on all 150 dates.** All 209 dates beat SPY over two years (by 18 to 127 points) and all cleared the hurdle. The median return was +95% on RICH, +86% on FAIR and +83% on CHEAP: the classes ranked the dates backwards.
  A stock that always rises makes every caution look wrong, so this says little about the method on other stocks.
- **The window explains much of it.** The P/E history starts in October 2006 and takes in 2008-2009, so 20 to 35 times earnings looked expensive against a median of 15 to 20. With a window from fiscal 2010 only, 75 of the 150 RICH dates would have read FAIR or CHEAP.
- **GAAP EPS hid the earning power.** Refinancing, purchase and option-holder costs held GAAP EPS at $2.22 to $3.02 through fiscal 2010 and 2011; FY2012 came in at $5.97. The company's adjusted EPS would have moved 44 RICH dates out of RICH.
  The rule stands: that figure also removes recurring costs. This is a known cost of the rule on a company that buys and refinances often.
- **No multiple ordered the dates this time.** The rank correlation with the two-year return is 0.02 for the P/E on the year's guide and 0.04 for the gap to the panic floor, against -0.85 and -0.69 in 2008-2009. The pattern of that range did not repeat.
  The price alone (-0.89) only says that the early dates did better.
- **Rising interest did not warn.** A rising interest share of sales went with better returns (0.52), and faster organic growth with worse ones (-0.28). Debt bought growth in these years and funded the special dividends. A few quarters seen many times.
- **The falls were small.** The deepest fall inside any two-year window was 21%, against 47% in 2008.

**What could be used from this, once tested elsewhere:** when a serial buyer's GAAP EPS holds large refinancing or purchase costs, read a RICH class next to the class on adjusted EPS before acting on it; and distrust a short P/E window that is mostly one crash and its recovery.
Both come from one stock picked from today's list of survivors, with overlapping two-year windows (about two to three independent observations). They are not evidence for a rule.

---

# 2014-2017 (209 dates, hindsight)

The same reading for the 209 dates from 2014-01-03 to 2017-12-29. Scored on 2026-12-23, only after the build, the validation outputs, the README part and the firewall result were committed and pushed (e2c076033, 6c99546f2, edace732b, 013442bd7,
e23920906). The session had not opened any earlier TDG outcome or this file before then. Every date has all four horizons. Dividends paid are in each return: the $25.00, $24.00 and $22.00 special dividends fall inside the two years of most dates, and the later ones
inside those of the last. The tables come from `findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-03 to 2014-12-26) | 19 | +49.8% | +37.0% to +64.5% | 19 | 19 | +34.1% | 0 |
| class RICH, legacy tier AVOID (2014-01-17 to 2014-11-07) | 33 | +48.4% | +25.2% to +62.7% | 31 | 33 | +26.2% | 0 |
| FY14E $6.32 (2014-01-03 to 2014-01-31) | 5 | +49.5% | +40.4% to +57.5% | 5 | 5 | +34.1% | 0 |
| FY14E $6.39 (2014-02-05 to 2014-05-02) | 13 | +36.0% | +25.2% to +43.9% | 11 | 13 | +25.1% | 0 |
| FY14E $6.45 (2014-05-07 to 2014-08-01) | 13 | +51.6% | +39.2% to +64.5% | 13 | 13 | +34.8% | 0 |
| FY14E $5.97 (2014-08-06 to 2014-11-07) | 14 | +57.2% | +50.1% to +62.7% | 14 | 14 | +31.6% | 0 |
| FY15E $7.64 (2014-11-14 to 2014-12-26) | 7 | +41.1% | +37.0% to +43.9% | 7 | 7 | +27.6% | 0 |
| latest print Q4 FY13 (2014-01-03 to 2014-01-31) | 5 | +49.5% | +40.4% to +57.5% | 5 | 5 | +34.1% | 0 |
| latest print Q1 FY14 (2014-02-05 to 2014-05-02) | 13 | +36.0% | +25.2% to +43.9% | 11 | 13 | +25.1% | 0 |
| latest print Q2 FY14 (2014-05-07 to 2014-08-01) | 13 | +51.6% | +39.2% to +64.5% | 13 | 13 | +34.8% | 0 |
| latest print Q3 FY14 (2014-08-06 to 2014-11-07) | 14 | +57.2% | +50.1% to +62.7% | 14 | 14 | +31.6% | 0 |
| latest print Q4 FY14 (2014-11-14 to 2014-12-26) | 7 | +41.1% | +37.0% to +43.9% | 7 | 7 | +27.6% | 0 |
3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +45.0% to +86.2%
1-year total returns: +11.2% to +43.2%. 2-year return less SPY: 19.0 to 48.4 points.
Deepest fall inside the two years: -23.4% to -16.1%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2015-01-02 to 2015-12-04) | 10 | +38.0% | +19.7% to +47.0% | 9 | 10 | +18.3% | 0 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-11-06) | 38 | +27.6% | +9.5% to +45.4% | 9 | 34 | +15.0% | 4 |
| class FAIR, legacy tier WATCHLIST (2015-11-13 to 2015-12-31) | 5 | +40.3% | +34.1% to +46.2% | 5 | 5 | +13.9% | 5 |
| FY15E $7.64 (2015-01-02 to 2015-05-01) | 18 | +22.1% | +9.5% to +38.7% | 4 | 15 | +19.3% | 3 |
| FY15E $7.69 (2015-05-06 to 2015-07-31) | 13 | +27.7% | +19.7% to +38.5% | 2 | 13 | +14.3% | 0 |
| FY15E $7.53 (2015-08-05 to 2015-11-06) | 14 | +35.9% | +24.5% to +47.0% | 9 | 13 | +14.3% | 1 |
| FY16E $9.32 (2015-11-13 to 2015-12-31) | 8 | +39.6% | +32.3% to +46.2% | 8 | 8 | +13.3% | 5 |
| latest print Q4 FY14 (2015-01-02 to 2015-01-23) | 4 | +38.0% | +18.9% to +38.7% | 3 | 4 | +25.3% | 0 |
| latest print Q1 FY15 (2015-01-28 to 2015-05-01) | 14 | +21.4% | +9.5% to +32.4% | 1 | 11 | +19.1% | 3 |
| latest print Q2 FY15 (2015-05-06 to 2015-07-31) | 13 | +27.7% | +19.7% to +38.5% | 2 | 13 | +14.3% | 0 |
| latest print Q3 FY15 (2015-08-05 to 2015-11-06) | 14 | +35.9% | +24.5% to +47.0% | 9 | 13 | +14.3% | 1 |
| latest print Q4 FY15 (2015-11-13 to 2015-12-31) | 8 | +39.6% | +32.3% to +46.2% | 8 | 8 | +13.3% | 5 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +54.9% to +91.1%
1-year total returns: -6.5% to +34.5%. 2-year return less SPY: -8.4 to 25.0 points.
Deepest fall inside the two years: -28.0% to -23.4%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-11-04) | 20 | +55.1% | +36.6% to +64.8% | 20 | 19 | +21.2% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2016-02-10 to 2016-02-10) | 1 | +70.3% | +70.3% to +70.3% | 1 | 1 | +37.3% | 1 |
| class FAIR, legacy tier ACCUMULATE (2016-02-19 to 2016-02-19) | 1 | +66.0% | +66.0% to +66.0% | 1 | 1 | +28.1% | 0 |
| class RICH, legacy tier AVOID (2016-05-27 to 2016-12-30) | 30 | +45.4% | +24.4% to +56.4% | 29 | 27 | +11.0% | 1 |
| FY16E $9.32 (2016-01-08 to 2016-02-05) | 5 | +54.8% | +45.4% to +61.7% | 5 | 4 | +17.0% | 5 |
| FY16E $9.6 (2016-02-10 to 2016-05-06) | 13 | +58.8% | +48.7% to +70.3% | 13 | 13 | +22.3% | 5 |
| FY16E $10 (2016-05-11 to 2016-08-05) | 13 | +48.9% | +45.4% to +53.7% | 13 | 13 | +10.0% | 1 |
| FY16E $10.2 (2016-08-10 to 2016-11-11) | 14 | +40.1% | +24.4% to +47.5% | 13 | 11 | +9.8% | 3 |
| FY17E $8.65 (2016-11-15 to 2016-12-30) | 7 | +43.5% | +37.8% to +56.4% | 7 | 7 | +31.6% | 0 |
| latest print Q4 FY15 (2016-01-08 to 2016-02-05) | 5 | +54.8% | +45.4% to +61.7% | 5 | 4 | +17.0% | 5 |
| latest print Q1 FY16 (2016-02-10 to 2016-05-06) | 13 | +58.8% | +48.7% to +70.3% | 13 | 13 | +22.3% | 5 |
| latest print Q2 FY16 (2016-05-11 to 2016-08-05) | 13 | +48.9% | +45.4% to +53.7% | 13 | 13 | +10.0% | 1 |
| latest print Q3 FY16 (2016-08-10 to 2016-11-11) | 14 | +40.1% | +24.4% to +47.5% | 13 | 11 | +9.8% | 3 |
| latest print Q4 FY16 (2016-11-15 to 2016-12-30) | 7 | +43.5% | +37.8% to +56.4% | 7 | 7 | +31.6% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +74.8% to +159.7%
1-year total returns: +3.4% to +43.7%. 2-year return less SPY: -5.1 to 32.7 points.
Deepest fall inside the two years: -28.0% to -18.0%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-11-03) | 19 | +84.3% | +41.7% to +113.1% | 19 | 19 | +44.9% | 0 |
| class RICH, legacy tier WATCHLIST (2017-01-20 to 2017-10-13) | 22 | +104.5% | +66.5% to +122.0% | 22 | 22 | +53.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-01-27 to 2017-12-29) | 6 | +118.5% | +70.7% to +128.1% | 6 | 6 | +71.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2017-03-24 to 2017-12-22) | 5 | +122.2% | +113.9% to +129.6% | 5 | 5 | +70.1% | 0 |
| FY17E $8.65 (2017-01-06 to 2017-02-03) | 5 | +66.5% | +41.7% to +84.4% | 5 | 5 | +47.7% | 0 |
| FY17E $9.29 (2017-02-08 to 2017-05-05) | 13 | +96.2% | +80.8% to +122.2% | 13 | 13 | +50.1% | 0 |
| FY17E $9.28 (2017-05-10 to 2017-11-03) | 26 | +101.1% | +70.4% to +122.0% | 26 | 26 | +51.4% | 0 |
| FY18E $11.9 (2017-11-10 to 2017-12-29) | 8 | +119.1% | +113.3% to +129.6% | 8 | 8 | +71.5% | 0 |
| latest print Q4 FY16 (2017-01-06 to 2017-02-03) | 5 | +66.5% | +41.7% to +84.4% | 5 | 5 | +47.7% | 0 |
| latest print Q1 FY17 (2017-02-08 to 2017-05-05) | 13 | +96.2% | +80.8% to +122.2% | 13 | 13 | +50.1% | 0 |
| latest print Q2 FY17 (2017-05-10 to 2017-08-04) | 13 | +83.3% | +70.4% to +102.4% | 13 | 13 | +44.3% | 0 |
| latest print Q3 FY17 (2017-08-09 to 2017-11-03) | 13 | +111.9% | +99.4% to +122.0% | 13 | 13 | +64.3% | 0 |
| latest print Q4 FY17 (2017-11-10 to 2017-12-29) | 8 | +119.1% | +113.3% to +129.6% | 8 | 8 | +71.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +60.4% to +235.6%
1-year total returns: +13.8% to +54.6%. 2-year return less SPY: 26.3 to 105.7 points.
Deepest fall inside the two years: -18.0% to -16.9%.

Where the two-year price landed among each model's scenarios: XBULL 13, BULL 172, BASE 24, BEAR 0.

## What the labels suggest (hypotheses only)

- **RICH was wrong on 166 of its 171 dates.** 138 of them cleared the hurdle and 164 beat SPY. Over all 209 dates the two-year return was +9.5% to +129.6%, 176 cleared the hurdle and 201 beat SPY. The median return was +45% on RICH and +57% on FAIR; the one CHEAP date (2016-02-10) made +70%.
- **The classes ordered the dates the right way round, weakly.** RICH did worse than FAIR in raw return, but its median lead over SPY was larger (26 points against 19), because all 52 dates of 2014 read RICH and did well. Year by year the mean lead was 15 points on FAIR against 12 on RICH in 2016, 92 against 70 in 2017, and 5 against 8 in 2015.
- **2015 was the one weak patch.** 48 of its 53 dates read RICH, at 25 to 32 times earnings, and only 23 of the 53 cleared the hurdle. The five RICH calls that held are four dates of 2015 (03-27, 04-02, 04-10, 08-28) and 2016-10-28. The price fell 28% inside the windows of the dates from 2015-03-27 to 2016-09-02.
- **Distance to the panic floor ordered the dates better than the P/E.** The rank correlation with the two-year return is -0.67 for the gap to the floor, -0.48 for Ratio B, -0.46 for the P/E's percentile and -0.28 for the P/E itself. In 2008-2009 the gap read -0.69, in 2010-2013 only 0.04.
  Within a year it reads 0.07 in 2014 and -0.18 in 2015, but -0.71 and -0.58 in 2016 and 2017.
- **The signals did not help.** The correlations are -0.23 for organic growth, 0.08 for net sales growth, 0.06 and 0.04 for the two margins, 0.14 for the interest burden and -0.10 for the composite.
- **The two excluded years matter.** Restarting the history after FY2014 would have turned 85 dates from November 2015 on CHEAP, in a span where every date but one cleared the hurdle. A stock that keeps rising rewards any call to buy; this is not evidence for the other rule.

**What could be used from this, once tested elsewhere:** on a stock that reads RICH for years, the distance to the panic floor and Ratio B may say more about entry dates than the class, and the best entry of 2014-2016 (2016-02-10, +70%) came after a large fall, at 20 times earnings. The 2017 dates did better still, on RICH.
Both come from one stock picked from today's list of survivors, with overlapping two-year windows (about two to three independent observations). They are not evidence for a rule.

# 2018-2021 (209 dates, hindsight)

The same reading for the 209 dates from 2018-01-05 to 2021-12-31. Scored on 2026-12-23, only after the build, the validation outputs, the README part and the firewall result were committed and pushed (ecc8590ad, 27f555ebe, 05c4a9536, 27e22147b).
The session had not opened any earlier TDG outcome or this file before then. Every date has all four horizons. Dividends paid are in each return: the $30.00 and $32.50 special dividends of 2019 fall inside the two years of most dates of 2018 and 2019, and the $18.50 of August 2022
inside those from August 2020. The tables come from `findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2018-01-05 to 2018-09-28) | 9 | +50.7% | +32.1% to +133.7% | 8 | 9 | +35.0% | 1 |
| class RICH, legacy tier AVOID (2018-01-26 to 2018-01-26) | 1 | +129.0% | +129.0% to +129.0% | 1 | 1 | +59.8% | 0 |
| class RICH, legacy tier WATCHLIST (2018-02-02 to 2018-07-27) | 2 | +129.7% | +31.5% to +129.7% | 1 | 2 | +65.1% | 0 |
| class CHEAP, legacy tier BUY (2018-02-07 to 2018-12-21) | 12 | +76.2% | +14.7% to +138.6% | 9 | 12 | +73.0% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2018-04-20 to 2018-12-28) | 10 | +62.1% | +15.6% to +100.5% | 6 | 10 | +49.7% | 10 |
| class FAIR, legacy tier ACCUMULATE (2018-05-11 to 2018-12-14) | 18 | +55.2% | +23.3% to +89.8% | 17 | 18 | +39.5% | 1 |
| FY18E $11.9 (2018-01-05 to 2018-02-02) | 5 | +129.7% | +124.9% to +133.7% | 5 | 5 | +66.2% | 0 |
| FY18E $15.6 (2018-02-07 to 2018-04-27) | 12 | +38.6% | +14.7% to +138.6% | 7 | 12 | +73.0% | 12 |
| FY18E $15.5 (2018-05-02 to 2018-08-03) | 14 | +35.2% | +23.3% to +61.1% | 9 | 14 | +45.2% | 4 |
| FY18E $15.8 (2018-08-08 to 2018-11-02) | 13 | +56.2% | +49.4% to +72.8% | 13 | 13 | +38.2% | 4 |
| FY19E $14.9 (2018-11-07 to 2018-12-28) | 8 | +92.7% | +61.7% to +105.5% | 8 | 8 | +40.8% | 4 |
| latest print Q4 FY17 (2018-01-05 to 2018-02-02) | 5 | +129.7% | +124.9% to +133.7% | 5 | 5 | +66.2% | 0 |
| latest print Q1 FY18 (2018-02-07 to 2018-04-27) | 12 | +38.6% | +14.7% to +138.6% | 7 | 12 | +73.0% | 12 |
| latest print Q2 FY18 (2018-05-02 to 2018-08-03) | 14 | +35.2% | +23.3% to +61.1% | 9 | 14 | +45.2% | 4 |
| latest print Q3 FY18 (2018-08-08 to 2018-11-02) | 13 | +56.2% | +49.4% to +72.8% | 13 | 13 | +38.2% | 4 |
| latest print Q4 FY18 (2018-11-07 to 2018-12-28) | 8 | +92.7% | +61.7% to +105.5% | 8 | 8 | +40.8% | 4 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +77.1% to +140.7%
1-year total returns: +12.0% to +92.5%. 2-year return less SPY: 5.9 to 111.5 points.
Deepest fall inside the two years: -62.6% to -16.9%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-01-04) | 1 | +90.7% | +90.7% to +90.7% | 1 | 1 | +42.4% | 1 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-01-25) | 3 | +81.9% | +76.9% to +93.3% | 3 | 3 | +37.6% | 0 |
| class RICH, legacy tier WATCHLIST (2019-02-01 to 2019-11-15) | 31 | +38.6% | +18.2% to +61.3% | 16 | 7 | +14.7% | 15 |
| class RICH, legacy tier AVOID (2019-02-15 to 2019-12-27) | 17 | +41.3% | +3.8% to +54.6% | 11 | 5 | +8.9% | 6 |
| FY19E $14.9 (2019-01-04 to 2019-02-01) | 5 | +81.9% | +60.9% to +93.3% | 5 | 5 | +37.6% | 1 |
| FY19E $15.1 (2019-02-06 to 2019-05-03) | 13 | +48.1% | +38.0% to +59.0% | 13 | 7 | +9.1% | 0 |
| FY19E $12.1 (2019-05-08 to 2019-08-02) | 13 | +47.4% | +38.6% to +61.3% | 13 | 4 | +15.9% | 0 |
| FY19E $13.3 (2019-08-07 to 2019-11-15) | 15 | +23.9% | +18.2% to +31.7% | 0 | 0 | +13.5% | 15 |
| FY20E $17 (2019-11-20 to 2019-12-27) | 6 | +11.2% | +3.8% to +15.5% | 0 | 0 | +8.2% | 6 |
| latest print Q4 FY18 (2019-01-04 to 2019-02-01) | 5 | +81.9% | +60.9% to +93.3% | 5 | 5 | +37.6% | 1 |
| latest print Q1 FY19 (2019-02-06 to 2019-05-03) | 13 | +48.1% | +38.0% to +59.0% | 13 | 7 | +9.1% | 0 |
| latest print Q2 FY19 (2019-05-08 to 2019-08-02) | 13 | +47.4% | +38.6% to +61.3% | 13 | 4 | +15.9% | 0 |
| latest print Q3 FY19 (2019-08-07 to 2019-11-15) | 15 | +23.9% | +18.2% to +31.7% | 0 | 0 | +13.5% | 15 |
| latest print Q4 FY19 (2019-11-20 to 2019-12-27) | 6 | +11.2% | +3.8% to +15.5% | 0 | 0 | +8.2% | 6 |
3y (52 dates with one): 15 of 52 cleared, 9 beat SPY; range +9.3% to +107.2%
1-year total returns: -28.1% to +104.4%. 2-year return less SPY: -42.7 to 42.7 points.
Deepest fall inside the two years: -62.6% to -62.6%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 36 | +11.9% | -6.1% to +38.6% | 3 | 11 | +21.0% | 25 |
| class FAIR, legacy tier ACCUMULATE (2020-03-13 to 2020-05-22) | 2 | +50.5% | +44.5% to +50.5% | 2 | 1 | +65.6% | 2 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-05-15) | 9 | +86.1% | +70.2% to +146.8% | 9 | 9 | +94.3% | 9 |
| class FAIR, legacy tier WATCHLIST (2020-05-29 to 2020-07-31) | 6 | +36.6% | +24.3% to +44.2% | 3 | 5 | +46.9% | 6 |
| FY20E $17 (2020-01-03 to 2020-01-31) | 5 | +1.4% | -6.1% to +11.0% | 0 | 0 | -2.8% | 5 |
| FY20E $14.9 (2020-02-05 to 2020-05-01) | 13 | +70.2% | -2.5% to +146.8% | 8 | 7 | +73.2% | 13 |
| FY20E $12.9 (2020-05-06 to 2020-11-06) | 27 | +26.2% | +8.3% to +82.8% | 9 | 19 | +28.6% | 16 |
| FY21E $8.14 (2020-11-13 to 2020-12-31) | 8 | +5.7% | +2.6% to +13.8% | 0 | 0 | +0.3% | 8 |
| latest print Q4 FY19 (2020-01-03 to 2020-01-31) | 5 | +1.4% | -6.1% to +11.0% | 0 | 0 | -2.8% | 5 |
| latest print Q1 FY20 (2020-02-05 to 2020-05-01) | 13 | +70.2% | -2.5% to +146.8% | 8 | 7 | +73.2% | 13 |
| latest print Q2 FY20 (2020-05-06 to 2020-07-31) | 13 | +29.9% | +11.5% to +82.8% | 6 | 8 | +44.5% | 13 |
| latest print Q3 FY20 (2020-08-05 to 2020-11-06) | 14 | +23.1% | +8.3% to +38.6% | 3 | 11 | +23.9% | 3 |
| latest print Q4 FY20 (2020-11-13 to 2020-12-31) | 8 | +5.7% | +2.6% to +13.8% | 0 | 0 | +0.3% | 8 |
3y (53 dates with one): 44 of 53 cleared, 44 beat SPY; range +8.5% to +182.7%
1-year total returns: -14.0% to +123.3%. 2-year return less SPY: -47.0 to 59.7 points.
Deepest fall inside the two years: -62.6% to -19.2%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +34.4% | +8.8% to +82.5% | 27 | 52 | +8.1% | 0 |
| FY21E $8.14 (2021-01-08 to 2021-11-12) | 45 | +31.8% | +8.8% to +57.2% | 20 | 45 | +5.9% | 0 |
| FY22E $10.4 (2021-11-17 to 2021-12-31) | 7 | +71.4% | +53.5% to +82.5% | 7 | 7 | +33.1% | 0 |
| latest print Q4 FY20 (2021-01-08 to 2021-02-05) | 5 | +20.1% | +8.8% to +31.8% | 0 | 5 | +3.3% | 0 |
| latest print Q1 FY21 (2021-02-10 to 2021-05-07) | 13 | +27.0% | +17.9% to +31.9% | 0 | 13 | +3.1% | 0 |
| latest print Q2 FY21 (2021-05-12 to 2021-08-06) | 13 | +38.0% | +22.1% to +45.4% | 8 | 13 | +2.7% | 0 |
| latest print Q3 FY21 (2021-08-11 to 2021-11-12) | 14 | +42.9% | +29.8% to +57.2% | 12 | 14 | +18.1% | 0 |
| latest print Q4 FY21 (2021-11-17 to 2021-12-31) | 7 | +71.4% | +53.5% to +82.5% | 7 | 7 | +33.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +71.3% to +147.8%
1-year total returns: -21.2% to +16.7%. 2-year return less SPY: 3.9 to 80.5 points.
Deepest fall inside the two years: -25.6% to -25.5%.

## What the labels suggest (hypotheses only)

- **The classes ordered the dates the right way round.** CHEAP held on all 32 dates (median two-year return +80%, 37 points ahead of SPY), FAIR made +52% and RICH +30%. Over all 209 dates the return was -6.1% to +146.8%, 117 cleared the hurdle and 146 beat SPY.
- **RICH held on 46 of 139 dates,** all from 2019-08-07 to 2020-12-31, before or just after the pandemic fall. All 52 RICH calls of 2021 failed against SPY (4 to 81 points ahead): they rested on a trough year's $8.14, and the earnings came back.
- **CHEAP rests on two spans.** In February to April 2018 twelve dates read CHEAP on an anchor that held a one-time tax benefit; they made +15% to +139%, the low ones because their two years end in the pandemic fall of March 2020. The other strong span is 2020-03-20 to 2020-05-15:
  nine CHEAP dates, +70% to +147%, on a February guide that the company withdrew only on 2020-05-05.
- **Distance to the panic floor and Ratio B again ranked entry dates best where the price moved most:** rank correlation with the two-year return -0.46 and -0.48 over the range, -0.80 and -0.84 in 2020, but about zero in 2018. The P/E's percentile reads -0.56. Against the return
  less SPY only the percentile keeps its strength (-0.52; the other two -0.19 and -0.12).
- **One signal helped in this range:** the change in the EBITDA As Defined margin (0.58, and 0.59 against SPY). It did not in 2014-2017 (about 0.05), and here it mostly separates 2019-2020, when Esterline and then the pandemic cut the margin, from 2018 and late 2021. The composite reads 0.27.
- **Every date from 2018-03-23 to 2020-02-21 had a fall of 63% inside its two years** and most still made money. The price of the CHEAP calls of 2018 was sitting through it.

**What could be used from this, once tested elsewhere:** the best entries came after a large fall, with the price at or near the panic floor and 18 to 25 times earnings (March to May 2020), as on 2016-02-10. And RICH on a trough year's earnings, with no guide, is a weak reason to stay out: it may be worth
flagging such dates apart from RICH on normal earnings. Both come from one stock picked from today's list of survivors, with overlapping two-year windows (about two to three independent observations) and one crash. They are not evidence for a rule.

# 2022-2026 (259 dates, hindsight)

The same reading for the 259 dates from 2022-01-07 to 2026-12-18. Scored on 2026-12-24, on completed closes to 2026-12-23, only after the build, the validation outputs, the README part and the firewall result were committed and pushed (d8b9914c2, 2db3b039f, a430935e7).
The session had not opened any earlier TDG outcome or this file before then. **155 dates have a two-year horizon** (to 2024-12-20), 103 a three-year, 207 a one-year and 233 a six-month one; the 26 dates after 2026-06-18 have no horizon yet, only the days since. The two-year
tables hold the 155. Dividends paid are in each return ($18.50, $35.00, $75.00 and $90.00). The tables come from `findings_tables.py 2022,2023,2024`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-11-04) | 43 | +115.8% | +57.8% to +178.6% | 43 | 43 | +70.3% | 0 |
| class RICH, legacy tier WATCHLIST (2022-10-14 to 2022-10-14) | 1 | +195.9% | +195.9% to +195.9% | 1 | 1 | +129.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-11-11 to 2022-12-30) | 8 | +124.5% | +115.4% to +137.1% | 8 | 8 | +99.8% | 0 |
| FY22E $10.4 (2022-01-07 to 2022-11-04) | 44 | +120.6% | +57.8% to +195.9% | 44 | 44 | +70.6% | 0 |
| FY23E $18.1 (2022-11-11 to 2022-12-30) | 8 | +124.5% | +115.4% to +137.1% | 8 | 8 | +99.8% | 0 |
| latest print Q4 FY21 (2022-01-07 to 2022-02-04) | 5 | +80.1% | +57.8% to +90.0% | 5 | 5 | +37.1% | 0 |
| latest print Q1 FY22 (2022-02-09 to 2022-05-06) | 13 | +93.2% | +80.5% to +132.0% | 13 | 13 | +41.0% | 0 |
| latest print Q2 FY22 (2022-05-11 to 2022-08-05) | 13 | +139.0% | +97.9% to +166.0% | 13 | 13 | +81.0% | 0 |
| latest print Q3 FY22 (2022-08-10 to 2022-11-04) | 13 | +145.9% | +95.1% to +195.9% | 13 | 13 | +106.7% | 0 |
| latest print Q4 FY22 (2022-11-11 to 2022-12-30) | 8 | +124.5% | +115.4% to +137.1% | 8 | 8 | +99.8% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +111.0% to +216.6%
1-year total returns: +2.0% to +68.6%. 2-year return less SPY: 54.6 to 128.7 points.
Deepest fall inside the two years: -25.5% to -11.8%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2023-01-06 to 2023-06-09) | 6 | +109.7% | +94.5% to +112.6% | 6 | 6 | +85.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-01-13 to 2023-08-04) | 25 | +91.8% | +82.4% to +115.6% | 25 | 25 | +71.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-08-09 to 2023-12-29) | 20 | +72.1% | +46.4% to +89.8% | 20 | 17 | +58.0% | 20 |
| class CHEAP, legacy tier WATCHLIST (2023-09-01 to 2023-09-01) | 1 | +65.6% | +65.6% to +65.6% | 1 | 1 | +51.2% | 1 |
| FY23E $18.1 (2023-01-06 to 2023-02-03) | 5 | +105.0% | +103.0% to +115.6% | 5 | 5 | +85.3% | 0 |
| FY23E $18.9 (2023-02-08 to 2023-05-05) | 13 | +93.0% | +85.3% to +112.6% | 13 | 13 | +74.2% | 0 |
| FY23E $19.7 (2023-05-10 to 2023-08-04) | 13 | +89.6% | +82.4% to +97.0% | 13 | 13 | +57.0% | 0 |
| FY23E $21 (2023-08-09 to 2023-11-03) | 13 | +74.2% | +65.6% to +89.8% | 13 | 13 | +59.6% | 13 |
| FY24E $27.6 (2023-11-10 to 2023-12-29) | 8 | +53.7% | +46.4% to +56.7% | 8 | 5 | +39.0% | 8 |
| latest print Q4 FY22 (2023-01-06 to 2023-02-03) | 5 | +105.0% | +103.0% to +115.6% | 5 | 5 | +85.3% | 0 |
| latest print Q1 FY23 (2023-02-08 to 2023-05-05) | 13 | +93.0% | +85.3% to +112.6% | 13 | 13 | +74.2% | 0 |
| latest print Q2 FY23 (2023-05-10 to 2023-08-04) | 13 | +89.6% | +82.4% to +97.0% | 13 | 13 | +57.0% | 0 |
| latest print Q3 FY23 (2023-08-09 to 2023-11-03) | 13 | +74.2% | +65.6% to +89.8% | 13 | 13 | +59.6% | 13 |
| latest print Q4 FY23 (2023-11-10 to 2023-12-29) | 8 | +53.7% | +46.4% to +56.7% | 8 | 5 | +39.0% | 8 |
3y (51 dates with one): 42 of 52 cleared, 22 beat SPY; range +33.3% to +145.1%
1-year total returns: +35.0% to +83.2%. 2-year return less SPY: -7.9 to 66.4 points.
Deepest fall inside the two years: -23.6% to -14.1%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-01-05) | 1 | +56.6% | +56.6% to +56.6% | 1 | 1 | +40.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2024-01-12 to 2024-12-20) | 14 | +15.7% | -4.7% to +52.8% | 4 | 3 | +6.6% | 6 |
| class FAIR, legacy tier AVOID (2024-02-16 to 2024-02-16) | 1 | +26.6% | +26.6% to +26.6% | 0 | 0 | +20.1% | 1 |
| class RICH, legacy tier AVOID (2024-02-23 to 2024-11-01) | 35 | +6.0% | -15.1% to +25.3% | 0 | 0 | +2.5% | 35 |
| FY24E $27.6 (2024-01-05 to 2024-02-02) | 5 | +50.2% | +42.4% to +56.6% | 5 | 4 | +30.0% | 5 |
| FY24E $26.1 (2024-02-09 to 2024-05-03) | 13 | +17.7% | +2.0% to +30.8% | 0 | 0 | +14.5% | 13 |
| FY24E $26.7 (2024-05-08 to 2024-08-02) | 13 | +11.4% | +1.7% to +18.7% | 0 | 0 | +3.4% | 12 |
| FY24E $26.9 (2024-08-07 to 2024-11-01) | 13 | -5.2% | -15.1% to +15.7% | 0 | 0 | -7.0% | 12 |
| FY25E $32.4 (2024-11-08 to 2024-12-20) | 7 | +2.2% | -4.7% to +9.3% | 0 | 0 | -2.1% | 1 |
| latest print Q4 FY23 (2024-01-05 to 2024-02-02) | 5 | +50.2% | +42.4% to +56.6% | 5 | 4 | +30.0% | 5 |
| latest print Q1 FY24 (2024-02-09 to 2024-05-03) | 13 | +17.7% | +2.0% to +30.8% | 0 | 0 | +14.5% | 13 |
| latest print Q2 FY24 (2024-05-08 to 2024-08-02) | 13 | +11.4% | +1.7% to +18.7% | 0 | 0 | +3.4% | 12 |
| latest print Q3 FY24 (2024-08-07 to 2024-11-01) | 13 | -5.2% | -15.1% to +15.7% | 0 | 0 | -7.0% | 12 |
| latest print Q4 FY24 (2024-11-08 to 2024-12-20) | 7 | +2.2% | -4.7% to +9.3% | 0 | 0 | -2.1% | 1 |
3y: none yet
1-year total returns: -3.0% to +38.0%. 2-year return less SPY: -52.0 to 6.6 points.
Deepest fall inside the two years: -33.6% to -23.6%.

## 2025 and 2026 (104 dates, no two-year horizon yet)

| Horizon | Class | Dates | Median total return | Range | Beat SPY |
|---|---|---|---|---|---|
| 1 year | FAIR (2025-01-03 to 2025-12-19) | 37 | -3.7% | -18.7% to +17.4% | 0 |
| 1 year | RICH (2025-05-02 to 2025-08-22) | 14 | -9.2% | -18.3% to -1.7% | 0 |
| 6 months | FAIR (2026-01-02 to 2026-06-18) | 18 | -6.4% | -11.8% to +2.4% | 1 |
| 6 months | RICH (2026-01-16 to 2026-01-30) | 3 | -14.5% | -15.1% to -12.4% | 0 |
| 6 months | CHEAP (2026-05-06 to 2026-06-05) | 4 | -2.4% | -7.6% to +5.9% | 1 |

The 2024-12-27 date has the one-year horizon only, so it is in none of these tables.

## What the labels suggest (hypotheses only)

- **The classes did not order the dates.** Over the 155 scored dates FAIR made +92% (median, two years), RICH +85% and CHEAP +71%. CHEAP held on all 22 of its dates, by the hurdle; 19 beat SPY.
- **RICH was wrong in 2022 and right in 2024.** All 44 RICH dates of 2022 cleared the hurdle and beat SPY (+58% to +196%): they rested on FY2021's $10.41, a recovering year with no guide, as in 2021. All 35 of 2024 held (-15% to +25%): there the anchor was a guide for a record year
  and the multiple 43 to 53 times.
- **No date since February 2024 has beaten SPY over two years (47 scored), and none since 2024-11-29 over one year.** Earnings kept rising (from $22.03 to $35.51 a share) while the multiple fell from about 50 to 30 times. FAIR in 2025 has so far lagged as RICH has.
- **Within a year the price signals still ranked the entries, except in 2023.** Rank correlation with the two-year return: gap to the panic floor -0.74 (2022), -0.09 (2023), -0.60 (2024); Ratio B -0.77, +0.49, -0.47. Over the three years together both are about zero (+0.14, +0.02),
  because the anchor rose 74% in one week of November 2022.
- **The composite and the EBITDA As Defined margin change ranked best over the range** (0.57 and 0.54; 0.66 and 0.70 against SPY), but the composite had the wrong sign inside 2023 (-0.71) and the margin inside 2022 (-0.60). They separate the recovery from 2024 rather than pick weeks.
- **The CHEAP run from 2026-05-06 is the first since early 2024 and is not scored.** Its first four dates made -7.6% to +5.9% in six months.

**What could be used from this, once tested elsewhere:** RICH on a depressed year's earnings with no guide failed on all 96 dates of 2021 and 2022, RICH on a guided record year held on all 35 of 2024. That is the split suggested after 2018-2021, seen again on the same stock; it needs other tickers before it is more than a
hypothesis. One stock picked from today's list of survivors, overlapping windows (about one and a half independent two-year observations), one recovery.

# Across 2008-2026 (991 dates, hindsight)

All five ranges together: 991 weekly dates, 2008-01-04 to 2026-12-18, of which 887 have a two-year horizon (to 2024-12-20). The tables are `retro/tools/all_years_summary.py TDG --tables`, checked by `--check`. Labels only, never inputs.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 186 | 186 (100%) | 89% | +83.9% | +57.1 | 98% |
| FAIR | 155 | 34 (22%) | 19% | +71.6% | +36.7 | 90% |
| RICH | 546 | 86 (16%) | 11% | +54.1% | +37.2 | 81% |
| All | 887 | 306 (34%) |  | +70.7% | +41.6 | 86% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 27.23-45.56 | 52/0/0 | +71.3% | +80.5 | 50 | 52 of 52 |
| 2009 | 30.94-50.07 | 42/4/7 | +138.1% | +96.8 | 53 | 42 of 53 |
| 2010 | 47.60-72.07 | 0/0/52 | +126.6% | +98.8 | 52 | 0 of 52 |
| 2011 | 76.62-98.45 | 4/4/44 | +97.0% | +64.8 | 52 | 4 of 52 |
| 2012 | 96.74-150.08 | 33/15/4 | +81.2% | +31.4 | 52 | 33 of 52 |
| 2013 | 136.22-162.48 | 0/3/50 | +77.8% | +46.2 | 53 | 0 of 53 |
| 2014 | 160.91-200.10 | 0/0/52 | +49.2% | +35.8 | 50 | 0 of 52 |
| 2015 | 197.75-243.08 | 0/5/48 | +30.3% | +7.0 | 23 | 9 of 53 |
| 2016 | 192.91-289.12 | 1/21/30 | +48.7% | +12.0 | 51 | 14 of 52 |
| 2017 | 210.04-286.50 | 0/11/41 | +101.8% | +77.7 | 52 | 0 of 52 |
| 2018 | 274.91-372.30 | 22/27/3 | +55.7% | +36.6 | 42 | 24 of 52 |
| 2019 | 340.97-591.29 | 1/3/48 | +42.5% | -5.7 | 31 | 22 of 52 |
| 2020 | 270.31-656.73 | 9/8/36 | +23.1% | -0.8 | 17 | 42 of 53 |
| 2021 | 553.28-673.22 | 0/0/52 | +34.3% | +33.5 | 27 | 0 of 52 |
| 2022 | 514.28-675.53 | 0/8/44 | +120.7% | +78.9 | 52 | 0 of 52 |
| 2023 | 649.03-1011.60 | 21/31/0 | +87.2% | +42.0 | 52 | 21 of 52 |
| 2024 | 978.61-1410.42 | 1/15/35 | +7.8% | -25.9 | 5 | 43 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 136 | +102.7% | +83.8 | 100% |
| tier ACCUMULATE | 144 | +83.1% | +44.8 | 97% |
| tier WATCHLIST | 268 | +75.9% | +42.1 | 86% |
| tier AVOID | 339 | +40.3% | +21.4 | 76% |
| price below the EPP floor | 20 | +156.5% | +104.8 | 100% |
| price above the EPP floor | 867 | +69.6% | +40.9 | 86% |
| CHEAP on the highest EPS of the history | 184 | +84.0% | +57.7 | 98% |
| CHEAP on a lower EPS | 2 | +78.2% | +31.6 | 100% |
| label holds in every robustness variant | 474 | +75.5% | +54.5 | 90% |
| label changes in some variant | 413 | +65.6% | +30.6 | 83% |

**What the years together suggest (hypotheses only):**

- **The stock, more than the label, made the return.** 714 of 887 dates cleared the 15% hurdle and 766 beat SPY whatever the class; calling every date CHEAP would have been right on 89%. CHEAP's 186 of 186 is nine points above that. FAIR (22%) and RICH (16%) were mostly wrong as calls, though each beat
  its own base rate by three to five points.
- **The order holds on average:** CHEAP +84%, FAIR +72%, RICH +54% (median, two years). It is not a rule for every span: inside 2022-2024 it is absent.
- **The entry price against its own past ranked the dates in nearly every year:** the gap to the panic floor has the right sign in 16 of 17 years (-0.34 over all dates), Ratio B in 14 (-0.46). All 20 dates below the floor beat SPY: 2008, 2009 and one in 2020.
- **RICH fails when the anchor is depressed.** With the EPS in use below the history's highest, RICH dates made +86% and 9% held; with it at the highest, +38% and 27%. Refinancing costs, dividend equivalents and the pandemic all depress GAAP EPS here for reasons that passed.
- **Waiting was the costly mistake.** AVOID dates still made +40% in two years, 21 points over SPY. The weak entries were 2015, 2019 to early 2020 and 2024, mostly at 25 to 53 times earnings after a run.
- **Where it stands on 2026-12-18:** $1,268.50, CHEAP, tier BUY, 30 times the FY2027 guide, at the 22nd percentile of a window whose median holds the pandemic's multiples, 7% above the panic floor. The run it belongs to started on 2026-05-06 and has no scored two-year return.

These are one company's figures, chosen because it is large today; 887 overlapping windows hold about eight or nine independent two-year periods. Test on other tickers; never fold back into the method.
