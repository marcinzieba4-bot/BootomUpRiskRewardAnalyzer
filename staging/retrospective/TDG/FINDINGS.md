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
