# DE retrospective findings (hindsight)

Five parts: 2008-2009 (105 dates, below), 2010-2013 (209 dates, after it), 2014-2017 (208 dates), 2018-2021 (209 dates) and 2022-2026 (259 dates), then a section across all years at the end. On 2026-12-23 the company's own EPS for 2006 and 2009 replaced GAAP in the 2008-2009 models (887d14a0c, a fact correction): no class,
tier or outcome moved, so the 2008-2009 part stands as first written.

Patterns seen in `outcome.json` for the 105 weekly dates from 2008-01-04 to 2009-12-31, all Deere & Company (NYSE: DE). They are **labels and hypotheses**: never feed them back
into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (ef270d6d2, 9ce743398, 814a0145b), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1, against
DURABLE, risk 2, then) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss both, FAIR should land between. The tables come from `retro/generators/de/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 51 | -13.6% | -39.8% to +162.0% | 14 | 25 | -24.1% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-04-18) | 1 | -32.3% | -32.3% to -32.3% | 0 | 0 | -47.7% | 0 |
| FY08E $4.685 (2008-01-04 to 2008-02-08) | 6 | -32.6% | -39.8% to -23.4% | 0 | 0 | -48.1% | 0 |
| FY08E $4.95 (2008-02-14 to 2008-05-09) | 13 | -27.7% | -35.9% to -21.8% | 0 | 0 | -44.5% | 0 |
| FY08E $5 (2008-05-15 to 2008-11-21) | 28 | +0.3% | -27.5% to +162.0% | 9 | 20 | -18.7% | 20 |
| FY09E $4.45 (2008-11-28 to 2008-12-26) | 5 | +124.9% | +112.9% to +151.9% | 5 | 5 | +71.6% | 5 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-08) | 6 | -32.6% | -39.8% to -23.4% | 0 | 0 | -48.1% | 0 |
| latest print Q1 FY08 (2008-02-14 to 2008-05-09) | 13 | -27.7% | -35.9% to -21.8% | 0 | 0 | -44.5% | 0 |
| latest print Q2 FY08 (2008-05-15 to 2008-08-08) | 13 | -17.1% | -27.5% to +1.8% | 0 | 5 | -27.6% | 5 |
| latest print Q3 FY08 (2008-08-14 to 2008-11-21) | 15 | +80.6% | -5.2% to +162.0% | 9 | 15 | +47.2% | 15 |
| latest print Q4 FY08 (2008-11-28 to 2008-12-26) | 5 | +124.9% | +112.9% to +151.9% | 5 | 5 | +71.6% | 5 |
3y (52 dates with one): 13 of 52 cleared, 52 beat SPY; range -3.9% to +158.1%
1-year total returns: -68.0% to 73.1%. 2-year return less SPY: -21.9 to 120.8 points.
Deepest fall inside the two years: -73.8% to -46.0%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +151.1% | +88.5% to +271.2% | 21 | 21 | +90.8% | 21 |
| class FAIR, legacy tier BUY (2009-05-21 to 2009-07-17) | 6 | +109.7% | +96.6% to +126.0% | 6 | 6 | +98.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-06-05 to 2009-08-14) | 6 | +85.3% | +62.4% to +97.8% | 6 | 6 | +85.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-08-20 to 2009-11-13) | 12 | +68.2% | +59.1% to +91.0% | 12 | 12 | +88.7% | 0 |
| class RICH, legacy tier WATCHLIST (2009-10-23 to 2009-11-20) | 2 | +55.8% | +51.4% to +55.8% | 2 | 2 | +72.5% | 0 |
| class RICH, legacy tier AVOID (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
| FY09E $4.45 (2009-01-02 to 2009-02-13) | 7 | +130.4% | +88.5% to +170.8% | 7 | 7 | +65.3% | 7 |
| FY09E $3.54 (2009-02-19 to 2009-05-15) | 13 | +170.8% | +109.2% to +271.2% | 13 | 13 | +97.5% | 13 |
| FY09E $2.6 (2009-05-21 to 2009-08-14) | 13 | +97.8% | +62.4% to +151.1% | 13 | 13 | +88.0% | 1 |
| FY09E $2.59 (2009-08-20 to 2009-11-20) | 14 | +65.5% | +51.4% to +91.0% | 14 | 14 | +87.8% | 0 |
| FY10E $2.13 (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-02-13) | 7 | +130.4% | +88.5% to +170.8% | 7 | 7 | +65.3% | 7 |
| latest print Q1 FY09 (2009-02-19 to 2009-05-15) | 13 | +170.8% | +109.2% to +271.2% | 13 | 13 | +97.5% | 13 |
| latest print Q2 FY09 (2009-05-21 to 2009-08-14) | 13 | +97.8% | +62.4% to +151.1% | 13 | 13 | +88.0% | 1 |
| latest print Q3 FY09 (2009-08-20 to 2009-11-20) | 14 | +65.5% | +51.4% to +91.0% | 14 | 14 | +87.8% | 0 |
| latest print Q4 FY09 (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +60.8% to +225.9%
1-year total returns: 21.8% to 137.8%. 2-year return less SPY: 24.5 to 172.6 points.
Deepest fall inside the two years: -46.0% to -20.9%.

## What the labels suggest (hypotheses only)

- **The class was wrong at both ends and right in the middle.** The call held on 46 of 105 dates: CHEAP on 46 of 73, FAIR on 0 of 12, RICH on 0 of 20. The first 27 dates (to 2008-07-03), all CHEAP, lost 14-40%
  over two years and trailed SPY; the 46 CHEAP dates from 2008-07-11 beat SPY; every FAIR and RICH date from May 2009 returned 39-126% and cleared the hurdle.
- **Both errors come from the same place, the earnings base.** In early 2008 the outlook put EPS at a record $4.69-5.01 and the price at 16-19 times it, near its median. In 2009 it had fallen to $2.13-2.60 and the price stood at
  14-27 times it. A multiple of the current year's earnings looked cheap near the peak and dear near the trough: the usual trap for a cyclical company, although the 10-Ks' words made the label DURABLE.
- **The rule for current-year EPS decided the 2009 classes.** With the last full year's EPS standing instead, 26 of the 32 FAIR and RICH dates would have been CHEAP. That reading was not chosen, and this result is no reason to
  choose it: the rule was fixed before the build on the precedent of other tickers.
- **The distance to the panic floor separated the dates better than the class did.** On or under the floor all 25 dates held and cleared the hurdle (medians +129% and +160%); up to 40% above it 21 of 24 beat SPY and 10 cleared;
  more than 40% above it the results split by year, 24 losses or lags in 2008 and 32 gains in 2009. The rank correlation of the gap with the two-year return is -0.52, of the price alone -0.97: mostly one crash and one recovery.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.52. It was highest (2.85) before the fall and lowest (1.50-1.80) in the recovery. The model-against-market gap had none (0.03).

**What could be used from this, once tested elsewhere:** for a company whose earnings swing with an industry, a CHEAP on record guided earnings and a RICH on cut ones both deserve a second look at a mid-cycle EPS, and a price at or
under the panic floor may say more than the class. These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (209 weekly dates, 2010-01-08 to 2013-12-31)

Scored on 2026-12-23, only after the range's point-in-time build, validation outputs, README part and firewall result were committed and pushed (e493da6a2, b1f4622a4, 5c643c4a9). Every date has its 6-month, 1-, 2- and 3-year
horizons. The tables come from `retro/generators/de/findings_tables.py 2010,2011,2012,2013`. Same warning: labels and hypotheses, never inputs.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-05-14) | 19 | +45.7% | +33.7% to +83.1% | 19 | 19 | +38.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-05-20 to 2010-10-01) | 6 | +25.3% | +18.5% to +53.4% | 2 | 2 | +20.7% | 2 |
| class CHEAP, legacy tier WATCHLIST (2010-05-28 to 2010-09-17) | 8 | +29.6% | +14.0% to +44.3% | 2 | 6 | +33.0% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-07-16 to 2010-09-24) | 5 | +21.4% | +18.5% to +33.8% | 1 | 1 | +20.1% | 5 |
| class FAIR, legacy tier AVOID (2010-08-06 to 2010-08-06) | 1 | +19.9% | +19.9% to +19.9% | 0 | 0 | +14.2% | 1 |
| class RICH, legacy tier WATCHLIST (2010-10-08 to 2010-11-19) | 7 | +14.8% | +12.8% to +15.8% | 0 | 0 | +3.5% | 7 |
| class CHEAP, legacy tier BUY (2010-11-26 to 2010-12-31) | 6 | +10.0% | +5.9% to +15.5% | 0 | 0 | -1.0% | 0 |
| FY10E $2.13 (2010-01-08 to 2010-02-12) | 6 | +70.1% | +47.7% to +83.1% | 6 | 6 | +55.0% | 0 |
| FY10E $3.04 (2010-02-18 to 2010-05-14) | 13 | +41.3% | +33.7% to +51.4% | 13 | 13 | +35.4% | 0 |
| FY10E $3.73 (2010-05-20 to 2010-11-19) | 27 | +21.3% | +12.8% to +53.4% | 5 | 9 | +16.5% | 21 |
| FY11E $4.89 (2010-11-26 to 2010-12-31) | 6 | +10.0% | +5.9% to +15.5% | 0 | 0 | -1.0% | 0 |
| latest print Q4 FY09 (2010-01-08 to 2010-02-12) | 6 | +70.1% | +47.7% to +83.1% | 6 | 6 | +55.0% | 0 |
| latest print Q1 FY10 (2010-02-18 to 2010-05-14) | 13 | +41.3% | +33.7% to +51.4% | 13 | 13 | +35.4% | 0 |
| latest print Q2 FY10 (2010-05-20 to 2010-08-13) | 13 | +29.6% | +19.9% to +53.4% | 5 | 9 | +31.9% | 13 |
| latest print Q3 FY10 (2010-08-19 to 2010-11-19) | 14 | +15.8% | +12.8% to +25.3% | 0 | 0 | +7.6% | 8 |
| latest print Q4 FY10 (2010-11-26 to 2010-12-31) | 6 | +10.0% | +5.9% to +15.5% | 0 | 0 | -1.0% | 0 |
3y (52 dates with one): 21 of 52 cleared, 21 beat SPY; range +10.1% to +99.6%
1-year total returns: -10.8% to 89.6%. 2-year return less SPY: -18.3 to 54.5 points.
Deepest fall inside the two years: -37.8% to -37.8%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-04-29) | 10 | +3.6% | -10.1% to +9.6% | 0 | 0 | -12.4% | 0 |
| class CHEAP, legacy tier BUY (2011-02-17 to 2011-12-30) | 42 | +11.9% | -7.7% to +31.9% | 0 | 0 | +9.4% | 0 |
| FY11E $4.89 (2011-01-07 to 2011-02-11) | 6 | +5.8% | +1.3% to +9.6% | 0 | 0 | -8.8% | 0 |
| FY11E $5.85 (2011-02-17 to 2011-05-13) | 13 | -2.2% | -10.1% to +9.6% | 0 | 0 | -11.7% | 0 |
| FY11E $6.21 (2011-05-19 to 2011-08-12) | 13 | +8.9% | -1.3% to +19.0% | 0 | 0 | +3.9% | 0 |
| FY11E $6.4 (2011-08-18 to 2011-11-18) | 14 | +17.7% | +10.9% to +31.9% | 0 | 0 | +15.6% | 0 |
| FY12E $7.72 (2011-11-25 to 2011-12-30) | 6 | +20.1% | +12.8% to +25.8% | 0 | 0 | +11.3% | 0 |
| latest print Q4 FY10 (2011-01-07 to 2011-02-11) | 6 | +5.8% | +1.3% to +9.6% | 0 | 0 | -8.8% | 0 |
| latest print Q1 FY11 (2011-02-17 to 2011-05-13) | 13 | -2.2% | -10.1% to +9.6% | 0 | 0 | -11.7% | 0 |
| latest print Q2 FY11 (2011-05-19 to 2011-08-12) | 13 | +8.9% | -1.3% to +19.0% | 0 | 0 | +3.9% | 0 |
| latest print Q3 FY11 (2011-08-18 to 2011-11-18) | 14 | +17.7% | +10.9% to +31.9% | 0 | 0 | +15.6% | 0 |
| latest print Q4 FY11 (2011-11-25 to 2011-12-30) | 6 | +20.1% | +12.8% to +25.8% | 0 | 0 | +11.3% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.2% to +36.3%
1-year total returns: -16.2% to 30.5%. 2-year return less SPY: -40.5 to -10.2 points.
Deepest fall inside the two years: -37.8% to -20.7%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +14.0% | +0.3% to +33.0% | 1 | 0 | +5.7% | 1 |
| FY12E $7.72 (2012-01-06 to 2012-02-10) | 6 | +7.1% | +0.3% to +14.0% | 0 | 0 | -1.1% | 0 |
| FY12E $8.02 (2012-02-16 to 2012-05-11) | 13 | +15.9% | +6.5% to +24.3% | 0 | 0 | +5.6% | 0 |
| FY12E $8.28 (2012-05-17 to 2012-08-10) | 13 | +20.8% | +14.7% to +33.0% | 1 | 0 | +14.7% | 1 |
| FY12E $7.77 (2012-08-16 to 2012-11-16) | 14 | +6.1% | +3.0% to +17.7% | 0 | 0 | +6.0% | 0 |
| FY13E $8.12 (2012-11-23 to 2012-12-28) | 6 | +9.4% | +5.5% to +11.2% | 0 | 0 | +3.9% | 0 |
| latest print Q4 FY11 (2012-01-06 to 2012-02-10) | 6 | +7.1% | +0.3% to +14.0% | 0 | 0 | -1.1% | 0 |
| latest print Q1 FY12 (2012-02-16 to 2012-05-11) | 13 | +15.9% | +6.5% to +24.3% | 0 | 0 | +5.6% | 0 |
| latest print Q2 FY12 (2012-05-17 to 2012-08-10) | 13 | +20.8% | +14.7% to +33.0% | 1 | 0 | +14.7% | 1 |
| latest print Q3 FY12 (2012-08-16 to 2012-11-16) | 14 | +6.1% | +3.0% to +17.7% | 0 | 0 | +6.0% | 0 |
| latest print Q4 FY12 (2012-11-23 to 2012-12-28) | 6 | +9.4% | +5.5% to +11.2% | 0 | 0 | +3.9% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.6% to +38.4%
1-year total returns: -2.3% to 24.4%. 2-year return less SPY: -47.4 to -16.5 points.
Deepest fall inside the two years: -20.7% to -14.9%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-11-29) | 47 | +4.7% | -5.3% to +24.3% | 0 | 0 | +4.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-02-01 to 2013-12-13) | 3 | -5.4% | -6.2% to -1.3% | 0 | 0 | -0.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-12-20 to 2013-12-31) | 3 | -10.0% | -11.6% to -8.6% | 0 | 0 | -4.7% | 0 |
| FY13E $8.12 (2013-01-04 to 2013-02-08) | 6 | +0.6% | -5.4% to +4.5% | 0 | 0 | -3.6% | 0 |
| FY13E $8.4 (2013-02-14 to 2013-05-10) | 13 | +6.9% | +1.7% to +11.1% | 0 | 0 | +0.5% | 0 |
| FY13E $8.39 (2013-05-16 to 2013-08-09) | 13 | +17.6% | +4.7% to +24.3% | 0 | 0 | +4.9% | 0 |
| FY13E $8.86 (2013-08-15 to 2013-11-15) | 14 | +1.4% | -5.3% to +17.2% | 0 | 0 | +7.2% | 0 |
| FY14E $8.63 (2013-11-21 to 2013-12-31) | 7 | -6.2% | -11.6% to -0.6% | 0 | 0 | -0.4% | 0 |
| latest print Q4 FY12 (2013-01-04 to 2013-02-08) | 6 | +0.6% | -5.4% to +4.5% | 0 | 0 | -3.6% | 0 |
| latest print Q1 FY13 (2013-02-14 to 2013-05-10) | 13 | +6.9% | +1.7% to +11.1% | 0 | 0 | +0.5% | 0 |
| latest print Q2 FY13 (2013-05-16 to 2013-08-09) | 13 | +17.6% | +4.7% to +24.3% | 0 | 0 | +4.9% | 0 |
| latest print Q3 FY13 (2013-08-15 to 2013-11-15) | 14 | +1.4% | -5.3% to +17.2% | 0 | 0 | +7.2% | 0 |
| latest print Q4 FY13 (2013-11-21 to 2013-12-31) | 7 | -6.2% | -11.6% to -0.6% | 0 | 0 | -0.4% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -16.0% to +28.4%
1-year total returns: -7.0% to 14.8%. 2-year return less SPY: -43.3 to -4.5 points.
Deepest fall inside the two years: -25.1% to -15.4%.

## What the 2010-2013 labels suggest (hypotheses only)

- **The class failed again, the other way round.** The call held on 22 of 209 dates: CHEAP on 9 of 174, FAIR on 6 of 9, RICH on 7 of 26. The 19 RICH dates to May 2010 returned 34-83% and all cleared the hurdle, like the RICH dates of 2009.
  Every one of the 160 CHEAP dates after 2010-10-01 trailed SPY over two years, by 4.5 to 47 points; one cleared the hurdle. The returns were not a crash (-10% to +33%): the stock went sideways while the market rose.
- **Low multiple, record earnings.** From August 2011 the price stood at 9-12 times guided earnings that set a record each year, in the lowest third of its own range. The multiple stayed low. Together with 2008-2009 the pattern is the
  same: near trough earnings the class said RICH and the stock did well; near peak earnings it said CHEAP and the stock did badly or lagged.
- **The panic floor did not repeat its 2008-2009 result.** There, all 25 dates on or under the floor cleared the hurdle. Here, of 20 such dates one cleared it and none beat SPY. The rank correlation of the gap to the floor with the
  two-year return is +0.14, against -0.52 before. The first result came from one crash.
- **No signal ranked the returns.** Rank correlations with the two-year return: proxy composite -0.09, model-against-market gap -0.01, Ratio B +0.06; the price alone -0.86, as in any range where a stock rises and then stalls.
- **The hindsight in the judgement calls did not flatter the series.** Reading 2009 at the company's $2.84 rather than GAAP turned eleven dates of July to November 2010 away from CHEAP and one of December 2013 to it.

**What could be used from this, once tested elsewhere:** for a company with cyclical earnings, a CHEAP that rests on a low multiple of record guided earnings is weak evidence. A second reading on mid-cycle earnings (for example the ten-year
average EPS) is worth testing on other tickers. The panic floor should not be trusted from one stock and one crash. The windows overlap: these 209 dates are about three independent observations.

# 2014-2017 (208 weekly dates, 2014-01-10 to 2017-12-29)

Scored on 2026-12-23, only after the range's point-in-time build, validation outputs, README part and firewall result were committed and pushed (d1bf45cad, 2687cb47c, 1d46f39d2, 50abb5fae). Every date has its 6-month, 1-, 2- and 3-year
horizons. The tables come from `retro/generators/de/findings_tables.py 2014,2015,2016,2017`. Same warning: labels and hypotheses, never inputs.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2014-01-10 to 2014-11-14) | 12 | -6.4% | -12.9% to +10.2% | 0 | 0 | -9.4% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-24 to 2014-11-21) | 26 | -2.7% | -8.1% to +11.5% | 0 | 1 | -5.8% | 1 |
| class CHEAP, legacy tier BUY (2014-02-21 to 2014-10-10) | 8 | +7.2% | -4.0% to +14.0% | 0 | 0 | -2.9% | 0 |
| class RICH, legacy tier AVOID (2014-11-28 to 2014-12-26) | 5 | +19.6% | +18.2% to +24.1% | 0 | 5 | -7.3% | 0 |
| FY14E $8.63 (2014-01-10 to 2014-02-07) | 5 | -7.3% | -12.9% to -4.0% | 0 | 0 | -1.8% | 0 |
| FY14E $8.79 (2014-02-13 to 2014-05-09) | 13 | -4.1% | -12.5% to +1.8% | 0 | 0 | -6.6% | 0 |
| FY14E $8.92 (2014-05-15 to 2014-08-08) | 13 | -3.7% | -8.1% to +1.1% | 0 | 0 | -9.4% | 2 |
| FY14E $8.49 (2014-08-14 to 2014-11-21) | 15 | +7.5% | -3.6% to +14.0% | 0 | 1 | -5.5% | 3 |
| FY15E $5.36 (2014-11-28 to 2014-12-26) | 5 | +19.6% | +18.2% to +24.1% | 0 | 5 | -7.3% | 0 |
| latest print Q4 FY13 (2014-01-10 to 2014-02-07) | 5 | -7.3% | -12.9% to -4.0% | 0 | 0 | -1.8% | 0 |
| latest print Q1 FY14 (2014-02-13 to 2014-05-09) | 13 | -4.1% | -12.5% to +1.8% | 0 | 0 | -6.6% | 0 |
| latest print Q2 FY14 (2014-05-15 to 2014-08-08) | 13 | -3.7% | -8.1% to +1.1% | 0 | 0 | -9.4% | 2 |
| latest print Q3 FY14 (2014-08-14 to 2014-11-21) | 15 | +7.5% | -3.6% to +14.0% | 0 | 1 | -5.5% | 3 |
| latest print Q4 FY14 (2014-11-28 to 2014-12-26) | 5 | +19.6% | +18.2% to +24.1% | 0 | 5 | -7.3% | 0 |
3y (51 dates with one): 21 of 51 cleared, 35 beat SPY; range +24.2% to +83.9%
1-year total returns: -14.1% to 14.1%. 2-year return less SPY: -29.4 to 12.4 points.
Deepest fall inside the two years: -26.3% to -25.1%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +40.6% | +22.1% to +111.9% | 34 | 53 | +6.3% | 0 |
| FY15E $5.36 (2015-01-02 to 2015-02-13) | 7 | +26.8% | +22.1% to +31.3% | 0 | 7 | -2.4% | 0 |
| FY15E $5.21 (2015-02-20 to 2015-05-15) | 13 | +28.5% | +24.5% to +33.1% | 1 | 13 | +3.5% | 0 |
| FY15E $5.59 (2015-05-22 to 2015-08-14) | 13 | +40.6% | +32.3% to +42.4% | 13 | 13 | +5.9% | 0 |
| FY15E $5.39 (2015-08-21 to 2015-11-20) | 14 | +69.6% | +45.7% to +87.8% | 14 | 14 | +45.1% | 0 |
| FY16E $4.31 (2015-11-27 to 2015-12-31) | 6 | +106.0% | +94.2% to +111.9% | 6 | 6 | +54.9% | 0 |
| latest print Q4 FY14 (2015-01-02 to 2015-02-13) | 7 | +26.8% | +22.1% to +31.3% | 0 | 7 | -2.4% | 0 |
| latest print Q1 FY15 (2015-02-20 to 2015-05-15) | 13 | +28.5% | +24.5% to +33.1% | 1 | 13 | +3.5% | 0 |
| latest print Q2 FY15 (2015-05-22 to 2015-08-14) | 13 | +40.6% | +32.3% to +42.4% | 13 | 13 | +5.9% | 0 |
| latest print Q3 FY15 (2015-08-21 to 2015-11-20) | 14 | +69.6% | +45.7% to +87.8% | 14 | 14 | +45.1% | 0 |
| latest print Q4 FY15 (2015-11-27 to 2015-12-31) | 6 | +106.0% | +94.2% to +111.9% | 6 | 6 | +54.9% | 0 |
3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +49.8% to +120.5%
1-year total returns: -15.8% to 38.9%. 2-year return less SPY: 8.4 to 76.0 points.
Deepest fall inside the two years: -26.3% to -12.8%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +84.5% | +42.2% to +138.1% | 52 | 52 | +69.0% | 0 |
| FY16E $4.31 (2016-01-08 to 2016-02-12) | 6 | +125.9% | +106.4% to +138.1% | 6 | 6 | +67.2% | 0 |
| FY16E $4.09 (2016-02-19 to 2016-05-13) | 13 | +96.8% | +69.3% to +126.3% | 13 | 13 | +67.8% | 0 |
| FY16E $3.79 (2016-05-20 to 2016-08-12) | 13 | +84.3% | +70.8% to +105.9% | 13 | 13 | +76.9% | 0 |
| FY16E $4.28 (2016-08-19 to 2016-11-18) | 14 | +76.9% | +58.3% to +89.2% | 14 | 14 | +72.6% | 0 |
| FY17E $4.43 (2016-11-25 to 2016-12-30) | 6 | +46.9% | +42.2% to +57.5% | 6 | 6 | +45.5% | 0 |
| latest print Q4 FY15 (2016-01-08 to 2016-02-12) | 6 | +125.9% | +106.4% to +138.1% | 6 | 6 | +67.2% | 0 |
| latest print Q1 FY16 (2016-02-19 to 2016-05-13) | 13 | +96.8% | +69.3% to +126.3% | 13 | 13 | +67.8% | 0 |
| latest print Q2 FY16 (2016-05-20 to 2016-08-12) | 13 | +84.3% | +70.8% to +105.9% | 13 | 13 | +76.9% | 0 |
| latest print Q3 FY16 (2016-08-19 to 2016-11-18) | 14 | +76.9% | +58.3% to +89.2% | 14 | 14 | +72.6% | 0 |
| latest print Q4 FY16 (2016-11-25 to 2016-12-30) | 6 | +46.9% | +42.2% to +57.5% | 6 | 6 | +45.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +69.8% to +129.2%
1-year total returns: 32.8% to 69.0%. 2-year return less SPY: 19.0 to 85.1 points.
Deepest fall inside the two years: -23.9% to -12.8%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-11-17) | 46 | +38.5% | +15.9% to +62.1% | 37 | 41 | +31.3% | 4 |
| class RICH, legacy tier WATCHLIST (2017-11-24 to 2017-12-29) | 6 | +15.8% | +12.7% to +24.4% | 0 | 1 | +6.5% | 5 |
| FY17E $4.43 (2017-01-06 to 2017-02-10) | 6 | +54.5% | +47.3% to +59.0% | 6 | 6 | +39.9% | 0 |
| FY17E $4.69 (2017-02-17 to 2017-05-12) | 13 | +52.0% | +42.6% to +62.1% | 13 | 13 | +35.6% | 0 |
| FY17E $6.2 (2017-05-19 to 2017-08-11) | 13 | +26.5% | +15.9% to +38.5% | 6 | 8 | +21.2% | 4 |
| FY17E $6.38 (2017-08-18 to 2017-11-17) | 14 | +37.0% | +31.6% to +43.6% | 12 | 14 | +23.7% | 0 |
| FY18E $7.98 (2017-11-24 to 2017-12-29) | 6 | +15.8% | +12.7% to +24.4% | 0 | 1 | +6.5% | 5 |
| latest print Q4 FY16 (2017-01-06 to 2017-02-10) | 6 | +54.5% | +47.3% to +59.0% | 6 | 6 | +39.9% | 0 |
| latest print Q1 FY17 (2017-02-17 to 2017-05-12) | 13 | +52.0% | +42.6% to +62.1% | 13 | 13 | +35.6% | 0 |
| latest print Q2 FY17 (2017-05-19 to 2017-08-11) | 13 | +26.5% | +15.9% to +38.5% | 6 | 8 | +21.2% | 4 |
| latest print Q3 FY17 (2017-08-18 to 2017-11-17) | 14 | +37.0% | +31.6% to +43.6% | 12 | 14 | +23.7% | 0 |
| latest print Q4 FY17 (2017-11-24 to 2017-12-29) | 6 | +15.8% | +12.7% to +24.4% | 0 | 1 | +6.5% | 5 |
3y (52 dates with one): 29 of 52 cleared, 43 beat SPY; range +19.5% to +98.6%
1-year total returns: -7.6% to 62.3%. 2-year return less SPY: -9.8 to 37.1 points.
Deepest fall inside the two years: -23.9% to -23.9%.

## What the 2014-2017 labels suggest (hypotheses only)

- **The class failed a third time, and most on RICH.** The call held on 14 of 208 dates: CHEAP on 1 of 34, FAIR on 4 of 12, RICH on 9 of 162. Of the 162 RICH dates from 2014-11-28, 152 beat SPY over two years and 123 cleared the
  hurdle (median +48.8%, range +12.7% to +138.1%). All 52 dates of 2016, at 19-25 times the year's earnings, cleared it. None of the 46 CHEAP and FAIR dates of 2014 did (-12.9% to +14.0%), and one of them beat SPY.
- **It is the earnings base again.** The net income outlook fell from $3.3B to $1.2B between 2014 and May 2016 and rose to $2.6B by the end of 2017. The class turned RICH with the first cut and stayed there through the trough. In all three
  ranges it called the stock dear near trough earnings, before good returns, and cheap near peak earnings, before weak ones.
- **RICH came right only when earnings had recovered.** Its nine hits are in May and June 2017 (4) and December 2017 (5), after the outlook had been raised.
- **The measures ranked the returns backwards.** Rank correlations with the two-year return: model-against-market gap -0.82, Ratio B +0.80 (a higher ratio is meant to be worse), conservative return -0.74, gap to the panic floor +0.59, proxy composite -0.47, price
  -0.42. The gap to the floor has now had three signs and sizes in three ranges (-0.52, +0.14, +0.59), so it ranks nothing reliably. No date of this range stood under its floor.
- **The hindsight in the judgement calls did not flatter the series.** The rule for current-year EPS turned the class RICH a year earlier than last year's EPS would have, and those early RICH dates were wrong.

**What could be used from this, once tested elsewhere:** the hypothesis of the first two parts gains a third range: for a company with cyclical earnings, read a RICH on cut earnings and a CHEAP on record ones against a mid-cycle EPS (for example the ten-year average) before
acting on either. It is still one stock, and the 208 dates are about three or four independent observations. It is not evidence for a rule, and nothing here goes back into the method.

# 2018-2021 (209 weekly dates, 2018-01-05 to 2021-12-31)

Scored on 2026-12-24, only after the range's point-in-time build, validation outputs, README part and firewall result were committed and pushed (807f67b3d, 60d4525fc, bf9005cd3). Every date has its 6-month, 1-, 2- and 3-year
horizons. The tables come from `retro/generators/de/findings_tables.py 2018,2019,2020,2021`. Same warning: labels and hypotheses, never inputs.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2018-01-05 to 2018-03-16) | 7 | +2.6% | -23.2% to +13.1% | 0 | 0 | -1.1% | 7 |
| class RICH, legacy tier AVOID (2018-01-12 to 2018-01-26) | 3 | +5.9% | +2.6% to +6.8% | 0 | 0 | -4.4% | 3 |
| class CHEAP, legacy tier WATCHLIST (2018-03-02 to 2018-12-28) | 15 | +51.8% | -9.7% to +87.8% | 12 | 12 | +13.1% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2018-03-23 to 2018-12-21) | 21 | +11.2% | -21.0% to +91.5% | 5 | 7 | +11.2% | 7 |
| class CHEAP, legacy tier BUY (2018-07-13 to 2018-08-10) | 3 | +31.1% | +23.4% to +43.0% | 1 | 3 | +15.8% | 3 |
| class FAIR, legacy tier WATCHLIST (2018-09-21 to 2018-11-30) | 3 | +49.0% | +44.1% to +72.8% | 3 | 3 | +8.5% | 0 |
| FY18E $7.98 (2018-01-05 to 2018-02-09) | 6 | +6.8% | -0.4% to +13.1% | 0 | 0 | -1.1% | 6 |
| FY18E $8.83 (2018-02-16 to 2018-05-11) | 13 | -2.5% | -23.2% to +10.7% | 0 | 0 | +7.3% | 4 |
| FY18E $9.42 (2018-05-18 to 2018-08-10) | 13 | +14.2% | -7.8% to +43.0% | 1 | 5 | +11.2% | 5 |
| FY18E $9.45 (2018-08-17 to 2018-11-16) | 14 | +51.8% | +41.5% to +80.7% | 14 | 14 | +14.0% | 12 |
| FY19E $11.1 (2018-11-23 to 2018-12-28) | 6 | +87.1% | +72.8% to +91.5% | 6 | 6 | +24.2% | 5 |
| latest print Q4 FY17 (2018-01-05 to 2018-02-09) | 6 | +6.8% | -0.4% to +13.1% | 0 | 0 | -1.1% | 6 |
| latest print Q1 FY18 (2018-02-16 to 2018-05-11) | 13 | -2.5% | -23.2% to +10.7% | 0 | 0 | +7.3% | 4 |
| latest print Q2 FY18 (2018-05-18 to 2018-08-10) | 13 | +14.2% | -7.8% to +43.0% | 1 | 5 | +11.2% | 5 |
| latest print Q3 FY18 (2018-08-17 to 2018-11-16) | 14 | +51.8% | +41.5% to +80.7% | 14 | 14 | +14.0% | 12 |
| latest print Q4 FY18 (2018-11-23 to 2018-12-28) | 6 | +87.1% | +72.8% to +91.5% | 6 | 6 | +24.2% | 5 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +76.6% to +184.6%
1-year total returns: -11.3% to 32.4%. 2-year return less SPY: -24.9 to 48.6 points.
Deepest fall inside the two years: -38.2% to -22.3%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-08-23) | 21 | +133.5% | +80.5% to +189.1% | 21 | 21 | +41.4% | 0 |
| class FAIR, legacy tier AVOID (2019-01-18 to 2019-05-03) | 4 | +127.7% | +83.1% to +130.3% | 4 | 4 | +41.1% | 0 |
| class RICH, legacy tier AVOID (2019-06-21 to 2019-12-27) | 27 | +110.9% | +94.6% to +160.9% | 27 | 27 | +94.3% | 0 |
| FY19E $11.1 (2019-01-04 to 2019-02-08) | 6 | +88.4% | +80.5% to +98.5% | 6 | 6 | +20.0% | 0 |
| FY19E $11.2 (2019-02-15 to 2019-05-10) | 13 | +130.9% | +100.7% to +154.8% | 13 | 13 | +41.1% | 0 |
| FY19E $10.2 (2019-05-17 to 2019-08-09) | 13 | +125.6% | +106.1% to +189.1% | 13 | 13 | +80.8% | 0 |
| FY19E $10 (2019-08-16 to 2019-11-22) | 15 | +110.8% | +94.6% to +160.9% | 15 | 15 | +94.4% | 0 |
| FY20E $9.12 (2019-11-29 to 2019-12-27) | 5 | +107.6% | +97.7% to +118.6% | 5 | 5 | +100.8% | 0 |
| latest print Q4 FY18 (2019-01-04 to 2019-02-08) | 6 | +88.4% | +80.5% to +98.5% | 6 | 6 | +20.0% | 0 |
| latest print Q1 FY19 (2019-02-15 to 2019-05-10) | 13 | +130.9% | +100.7% to +154.8% | 13 | 13 | +41.1% | 0 |
| latest print Q2 FY19 (2019-05-17 to 2019-08-09) | 13 | +125.6% | +106.1% to +189.1% | 13 | 13 | +80.8% | 0 |
| latest print Q3 FY19 (2019-08-16 to 2019-11-22) | 15 | +110.8% | +94.6% to +160.9% | 15 | 15 | +94.4% | 0 |
| latest print Q4 FY19 (2019-11-29 to 2019-12-27) | 5 | +107.6% | +97.7% to +118.6% | 5 | 5 | +100.8% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +85.3% to +192.6%
1-year total returns: -26.5% to 57.7%. 2-year return less SPY: 29.9 to 139.8 points.
Deepest fall inside the two years: -38.2% to -37.4%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 45 | +91.2% | +52.1% to +192.0% | 45 | 45 | +99.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-03-20 to 2020-03-20) | 1 | +276.3% | +276.3% to +276.3% | 1 | 1 | +224.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-03-27 to 2020-05-15) | 4 | +212.9% | +180.8% to +228.2% | 4 | 4 | +168.8% | 0 |
| class RICH, legacy tier WATCHLIST (2020-04-17 to 2020-05-01) | 3 | +196.3% | +178.4% to +220.7% | 3 | 3 | +164.5% | 0 |
| FY20E $9.12 (2020-01-03 to 2020-02-14) | 7 | +123.0% | +103.4% to +140.1% | 7 | 7 | +108.7% | 0 |
| FY20E $9.14 (2020-02-21 to 2020-03-20) | 5 | +142.0% | +111.9% to +276.3% | 5 | 5 | +130.5% | 0 |
| FY20E $9.94 (2020-03-27 to 2020-05-15) | 8 | +196.7% | +178.4% to +228.2% | 8 | 8 | +167.7% | 0 |
| FY20E $5.69 (2020-05-22 to 2020-08-14) | 13 | +99.0% | +73.0% to +141.9% | 13 | 13 | +128.6% | 0 |
| FY20E $7.12 (2020-08-21 to 2020-11-20) | 14 | +63.3% | +52.1% to +89.1% | 14 | 14 | +60.6% | 0 |
| FY21E $12 (2020-11-27 to 2020-12-31) | 6 | +71.6% | +62.2% to +79.0% | 6 | 6 | +40.0% | 0 |
| latest print Q4 FY19 (2020-01-03 to 2020-02-14) | 7 | +123.0% | +103.4% to +140.1% | 7 | 7 | +108.7% | 0 |
| latest print Q1 FY20 (2020-02-21 to 2020-05-15) | 13 | +192.0% | +111.9% to +276.3% | 13 | 13 | +164.5% | 0 |
| latest print Q2 FY20 (2020-05-22 to 2020-08-14) | 13 | +99.0% | +73.0% to +141.9% | 13 | 13 | +128.6% | 0 |
| latest print Q3 FY20 (2020-08-21 to 2020-11-20) | 14 | +63.3% | +52.1% to +89.1% | 14 | 14 | +60.6% | 0 |
| latest print Q4 FY20 (2020-11-27 to 2020-12-31) | 6 | +71.6% | +62.2% to +79.0% | 6 | 6 | +40.0% | 0 |
3y (53 dates with one): 48 of 53 cleared, 53 beat SPY; range +43.2% to +263.7%
1-year total returns: 28.6% to 236.4%. 2-year return less SPY: 40.4 to 177.1 points.
Deepest fall inside the two years: -37.4% to -16.7%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-05-14) | 19 | +13.3% | -1.1% to +51.7% | 7 | 16 | +3.8% | 3 |
| class FAIR, legacy tier WATCHLIST (2021-05-21 to 2021-12-23) | 18 | +13.5% | +1.3% to +25.8% | 0 | 16 | +10.5% | 16 |
| class CHEAP, legacy tier WATCHLIST (2021-06-18 to 2021-12-31) | 10 | +14.0% | +6.8% to +26.6% | 0 | 10 | +15.4% | 10 |
| class FAIR, legacy tier AVOID (2021-08-13 to 2021-08-13) | 1 | +15.7% | +15.7% to +15.7% | 0 | 1 | +3.7% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2021-10-01 to 2021-10-29) | 4 | +13.0% | +8.3% to +17.2% | 0 | 4 | +18.9% | 4 |
| FY21E $12 (2021-01-08 to 2021-02-12) | 6 | +47.7% | +34.0% to +51.7% | 6 | 6 | +27.6% | 0 |
| FY21E $15.2 (2021-02-19 to 2021-05-14) | 13 | +5.8% | -1.1% to +33.9% | 1 | 10 | +2.8% | 3 |
| FY21E $17.4 (2021-05-21 to 2021-08-13) | 13 | +18.1% | +1.3% to +26.6% | 0 | 11 | +9.6% | 11 |
| FY21E $18.5 (2021-08-20 to 2021-11-19) | 14 | +12.9% | +5.2% to +20.7% | 0 | 14 | +15.4% | 14 |
| FY22E $21.7 (2021-11-26 to 2021-12-31) | 6 | +14.0% | +4.1% to +19.5% | 0 | 6 | +14.6% | 6 |
| latest print Q4 FY20 (2021-01-08 to 2021-02-12) | 6 | +47.7% | +34.0% to +51.7% | 6 | 6 | +27.6% | 0 |
| latest print Q1 FY21 (2021-02-19 to 2021-05-14) | 13 | +5.8% | -1.1% to +33.9% | 1 | 10 | +2.8% | 3 |
| latest print Q2 FY21 (2021-05-21 to 2021-08-13) | 13 | +18.1% | +1.3% to +26.6% | 0 | 11 | +9.6% | 11 |
| latest print Q3 FY21 (2021-08-20 to 2021-11-19) | 14 | +12.9% | +5.2% to +20.7% | 0 | 14 | +15.4% | 14 |
| latest print Q4 FY21 (2021-11-26 to 2021-12-31) | 6 | +14.0% | +4.1% to +19.5% | 0 | 6 | +14.6% | 6 |
3y (52 dates with one): 0 of 52 cleared, 3 beat SPY; range -4.8% to +42.5%
1-year total returns: -13.2% to 30.8%. 2-year return less SPY: -2.1 to 43.0 points.
Deepest fall inside the two years: -34.1% to -34.1%.

## What the 2018-2021 labels suggest (hypotheses only)

- **The class held on 66 of 209 dates:** CHEAP on 36 of 53, FAIR on 17 of 52, RICH on 13 of 104. CHEAP did better than in the two ranges before, but its median return (+17.2%) is far below those of FAIR (+89.3%) and RICH (+92.9%): the order is upside down again.
- **When the stock was bought decided the result, not what the class said.** The first 32 dates (to 2018-08-10) returned -23% to +43% and one cleared the hurdle. All 132 dates from 2018-08-17 to 2021-02-19 cleared it and beat SPY (+34% to +276%),
  whatever their class: 82 RICH, 33 FAIR, 17 CHEAP. None of the 45 dates after that cleared it (-1% to +27%), though 40 beat SPY.
- **Dear on a cut outlook was wrong for a third time.** The 27 RICH dates of May to November 2020 stood at 25-36 times an outlook of $1.6-2.25B and returned 52% to 142%. The eight dates after the withdrawn outlook, read on last year's EPS, returned 178% to 228%.
- **CHEAP on a strong quarter carried forward was right only in part.** On the 22 CHEAP dates to August 2018 BASE stood at +34% to +37% a year; 5 held. The later ones held because the price had fallen (late 2018) or because SPY did worse (late 2021).
- **The measures ranked the returns backwards or barely.** Rank correlations with the two-year return: proxy composite -0.72, model-against-market gap -0.47, conservative return -0.44, Ratio B +0.33 (a higher ratio is meant to be worse), price -0.43.
  The gap to the panic floor reads -0.53, the right way, as in 2008-2009, after +0.14 and +0.59: still nothing reliable. The five dates within 20% of the floor returned 88% to 276%, and four of them are two sell-offs.
- **The hindsight in the judgement calls did not flatter the series.** Last year's EPS as the base would have made 95 FAIR and CHEAP dates RICH: right for the first ones of 2018,
  wrong for most of the others, which beat SPY. It was not chosen, and this is no reason to choose it either way.

**What could be used from this, once tested elsewhere:** the hypothesis of the earlier parts, a mid-cycle EPS beside the guided one, fits 2020 (RICH on cut earnings was wrong) but not 2021, when record guided earnings kept rising and the stock still beat SPY by a little. A second one: when BASE
rests on a single quarter's growth above about 20% a year, a CHEAP deserves a second reading at a normal growth rate. It is one stock, with overlapping windows and about three or four independent observations. It is not evidence for a rule, and nothing here goes back into the method.

# 2022-2026 (259 weekly dates, 2022-01-07 to 2026-12-18)

Scored on 2026-12-24, only after the range's point-in-time build, validation outputs, README part and firewall result were committed and pushed (f9f892d3c, 24e9c1c7e, 75989c406). Prices end with the completed close of 2026-12-23 (Yahoo has none for
12-22). 155 dates, to 2024-12-20, have their two years; 103 to 2023-12-22 have three. The tables come from `retro/generators/de/findings_tables.py 2022,2023,2024,2025,2026`. Same warning: labels and hypotheses, never inputs.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2022-01-07 to 2022-11-18) | 13 | +7.2% | +0.3% to +20.7% | 0 | 1 | +5.4% | 5 |
| class FAIR, legacy tier AVOID (2022-02-11 to 2022-02-11) | 1 | -0.4% | -0.4% to -0.4% | 0 | 0 | +0.1% | 0 |
| class RICH, legacy tier AVOID (2022-02-18 to 2022-08-12) | 16 | +0.6% | -6.7% to +14.1% | 0 | 0 | +3.4% | 16 |
| class CHEAP, legacy tier ACCUMULATE (2022-05-20 to 2022-10-14) | 11 | +20.0% | +3.7% to +28.4% | 0 | 0 | +24.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-08-26 to 2022-10-21) | 3 | +6.9% | +3.8% to +9.1% | 0 | 0 | +0.8% | 0 |
| class CHEAP, legacy tier BUY (2022-09-23 to 2022-12-30) | 8 | +6.3% | +1.3% to +28.3% | 0 | 0 | -9.2% | 0 |
| FY22E $21.7 (2022-01-07 to 2022-02-11) | 6 | +7.8% | -0.4% to +8.9% | 0 | 1 | +5.4% | 5 |
| FY22E $22.3 (2022-02-18 to 2022-05-13) | 13 | +0.4% | -6.7% to +14.1% | 0 | 0 | -0.1% | 13 |
| FY22E $23.4 (2022-05-20 to 2022-08-12) | 13 | +20.0% | -3.4% to +28.4% | 0 | 0 | +21.4% | 3 |
| FY22E $23.2 (2022-08-19 to 2022-11-18) | 14 | +9.1% | +0.3% to +28.3% | 0 | 0 | +3.5% | 0 |
| FY23E $27.3 (2022-11-25 to 2022-12-30) | 6 | +5.9% | +1.3% to +7.3% | 0 | 0 | -10.2% | 0 |
| latest print Q4 FY21 (2022-01-07 to 2022-02-11) | 6 | +7.8% | -0.4% to +8.9% | 0 | 1 | +5.4% | 5 |
| latest print Q1 FY22 (2022-02-18 to 2022-05-13) | 13 | +0.4% | -6.7% to +14.1% | 0 | 0 | -0.1% | 13 |
| latest print Q2 FY22 (2022-05-20 to 2022-08-12) | 13 | +20.0% | -3.4% to +28.4% | 0 | 0 | +21.4% | 3 |
| latest print Q3 FY22 (2022-08-19 to 2022-11-18) | 14 | +9.1% | +0.3% to +28.3% | 0 | 0 | +3.5% | 0 |
| latest print Q4 FY22 (2022-11-25 to 2022-12-30) | 6 | +5.9% | +1.3% to +7.3% | 0 | 0 | -10.2% | 0 |
3y (52 dates with one): 10 of 52 cleared, 7 beat SPY; range +2.7% to +74.8%
1-year total returns: -16.1% to 41.5%. 2-year return less SPY: -57.4 to 4.0 points.
Deepest fall inside the two years: -34.1% to -22.4%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-11-17) | 44 | +25.3% | +0.4% to +49.0% | 6 | 2 | +8.1% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2023-09-01 to 2023-12-08) | 5 | +30.3% | +16.8% to +35.0% | 1 | 0 | +28.9% | 1 |
| class FAIR, legacy tier ACCUMULATE (2023-12-15 to 2023-12-29) | 3 | +21.2% | +20.3% to +29.6% | 0 | 0 | +20.7% | 0 |
| FY23E $27.3 (2023-01-06 to 2023-02-10) | 6 | +15.2% | +0.4% to +18.5% | 0 | 0 | -4.4% | 0 |
| FY23E $30.1 (2023-02-17 to 2023-05-12) | 13 | +23.6% | +10.9% to +35.7% | 1 | 0 | +6.6% | 1 |
| FY23E $31.6 (2023-05-19 to 2023-08-11) | 13 | +28.9% | +16.3% to +49.0% | 4 | 2 | +7.6% | 4 |
| FY23E $33.8 (2023-08-18 to 2023-11-17) | 14 | +26.3% | +16.8% to +35.8% | 1 | 0 | +23.7% | 1 |
| FY24E $27.9 (2023-11-24 to 2023-12-29) | 6 | +30.3% | +20.3% to +35.0% | 1 | 0 | +28.9% | 1 |
| latest print Q4 FY22 (2023-01-06 to 2023-02-10) | 6 | +15.2% | +0.4% to +18.5% | 0 | 0 | -4.4% | 0 |
| latest print Q1 FY23 (2023-02-17 to 2023-05-12) | 13 | +23.6% | +10.9% to +35.7% | 1 | 0 | +6.6% | 1 |
| latest print Q2 FY23 (2023-05-19 to 2023-08-11) | 13 | +28.9% | +16.3% to +49.0% | 4 | 2 | +7.6% | 4 |
| latest print Q3 FY23 (2023-08-18 to 2023-11-17) | 14 | +26.3% | +16.8% to +35.8% | 1 | 0 | +23.7% | 1 |
| latest print Q4 FY23 (2023-11-24 to 2023-12-29) | 6 | +30.3% | +20.3% to +35.0% | 1 | 0 | +28.9% | 1 |
3y (51 dates with one): 36 of 52 cleared, 10 beat SPY; range +17.7% to +89.5%
1-year total returns: -19.1% to 27.9%. 2-year return less SPY: -56.3 to 4.9 points.
Deepest fall inside the two years: -22.7% to -18.9%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2024-01-05 to 2024-08-16) | 19 | +53.9% | +20.9% to +76.1% | 17 | 14 | +28.4% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2024-02-16 to 2024-08-09) | 4 | +80.8% | +70.6% to +83.1% | 4 | 4 | +35.6% | 4 |
| class FAIR, legacy tier WATCHLIST (2024-03-28 to 2024-07-26) | 10 | +48.1% | +40.6% to +65.8% | 10 | 9 | +38.0% | 5 |
| class RICH, legacy tier WATCHLIST (2024-08-23 to 2024-11-15) | 13 | +71.7% | +54.2% to +85.1% | 13 | 13 | +40.9% | 0 |
| class RICH, legacy tier AVOID (2024-11-22 to 2024-12-20) | 5 | +45.8% | +39.3% to +53.9% | 5 | 5 | +34.4% | 0 |
| FY24E $27.9 (2024-01-05 to 2024-02-09) | 6 | +37.7% | +20.9% to +56.9% | 4 | 1 | +24.6% | 3 |
| FY24E $27.1 (2024-02-16 to 2024-05-10) | 13 | +50.7% | +40.6% to +80.8% | 13 | 12 | +28.4% | 8 |
| FY24E $25.2 (2024-05-17 to 2024-08-09) | 13 | +61.7% | +44.5% to +83.1% | 13 | 13 | +40.2% | 4 |
| FY24E $25.4 (2024-08-16 to 2024-11-15) | 14 | +71.7% | +54.2% to +85.1% | 14 | 14 | +41.1% | 0 |
| FY25E $19.2 (2024-11-22 to 2024-12-20) | 5 | +45.8% | +39.3% to +53.9% | 5 | 5 | +34.4% | 0 |
| latest print Q4 FY23 (2024-01-05 to 2024-02-09) | 6 | +37.7% | +20.9% to +56.9% | 4 | 1 | +24.6% | 3 |
| latest print Q1 FY24 (2024-02-16 to 2024-05-10) | 13 | +50.7% | +40.6% to +80.8% | 13 | 12 | +28.4% | 8 |
| latest print Q2 FY24 (2024-05-17 to 2024-08-09) | 13 | +61.7% | +44.5% to +83.1% | 13 | 13 | +40.2% | 4 |
| latest print Q3 FY24 (2024-08-16 to 2024-11-15) | 14 | +71.7% | +54.2% to +85.1% | 14 | 14 | +41.1% | 0 |
| latest print Q4 FY24 (2024-11-22 to 2024-12-20) | 5 | +45.8% | +39.3% to +53.9% | 5 | 5 | +34.4% | 0 |
3y: none yet
1-year total returns: 1.1% to 49.3%. 2-year return less SPY: -29.2 to 48.3 points.
Deepest fall inside the two years: -20.1% to -18.9%.

## Windows still open (104 dates, 2024-12-27 to 2026-12-18)

All 104 are RICH with the tier AVOID, and none can be judged yet. What the prices show so far:

| Dates | Horizon reached | Dates | Median total return | Range | Beat SPY |
|---|---|---|---|---|---|
| 2024-12-27 to 2025-12-19 | one year | 52 | +24.9% | +5.0% to +50.2% | 35 |
| 2025-12-26 to 2026-06-18 | six months | 26 | +17.2% | -5.8% to +33.8% | 21 |
| 2026-06-26 to 2026-12-18 | none | 26 | | | |

## What the 2022-2026 labels suggest (hypotheses only)

- **The class held on 43 of the 155 scored dates:** CHEAP on 11 of 72, FAIR on 16 of 49, RICH on 16 of 34. The median two-year returns are again upside down: CHEAP +24%, FAIR +39%, RICH +41%.
- **CHEAP on peak earnings paid, but less than the index.** Every one of the 72 CHEAP dates made money over two years (+0.4% to +83%); 11 cleared the hurdle and 6 beat SPY. The 16 dates below the EPP floor (May to November 2023) returned 19% to 49%, and two of them beat SPY.
  The outlook of $9.75-10.0B was the top; two years later it stood at about $5B, and the multiple had doubled.
- **The date mattered more than the class, again.** Of the 104 dates of 2022 and 2023 three beat SPY; of the 51 of 2024 it was 45, whatever their class.
- **RICH held in 2022 and failed from August 2024.** The 16 dates of February to August 2022 returned -7% to +14%. The 18 dates from 2024-08-23 to 2024-12-20 returned 39% to 85%, on an outlook that was being cut: the fourth time in this series that dear on low earnings was wrong.
- **The measures of price ranked the returns the right way for once, the composite did not.** Rank correlations with the two-year return: gap to the panic floor -0.42, P/E percentile -0.37, price -0.14; proxy composite -0.41, conservative return -0.30, model-against-market gap -0.22.
- **The hindsight in the judgement calls did not flatter the series.** Last year's EPS as the base would have made 45 FAIR and RICH dates CHEAP and the divisions' outlooks added up would have moved 29 classes; neither was chosen, and this is no reason to choose either.

**What could be used from this, once tested elsewhere:** the hypothesis of the earlier parts, a mid-cycle EPS beside the guided one, fits only one end here. It would have called 2023 dearer, which was right against SPY. It would not have rescued late 2024: the ten-year mean EPS of the history was then $14.78, below the $19.19 the models used, so RICH would have stayed and been wrong.
That is one more turn of one cycle, and evidence against the simple form of the idea.

# DE across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py DE` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have
been right: a label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 406 | 103 (25%) | 56% | +12.7% | -18.3 | 24% |
| FAIR | 134 | 43 (32%) | 26% | +43.0% | +13.4 | 65% |
| RICH | 346 | 45 (13%) | 44% | +54.5% | +31.8 | 87% |
| All | 886 | 191 (22%) |  | +28.1% | +8.1 | 55% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.36-92.68 | 52/0/0 | -15.4% | -1.7 | 14 | 25 of 52 |
| 2009 | 25.51-56.33 | 21/12/20 | +96.6% | +58.4 | 53 | 21 of 53 |
| 2010 | 49.82-83.58 | 20/6/26 | +29.5% | +3.5 | 24 | 21 of 52 |
| 2011 | 64.57-98.60 | 52/0/0 | +9.7% | -24.6 | 0 | 0 of 52 |
| 2012 | 71.52-88.40 | 52/0/0 | +12.6% | -32.0 | 1 | 1 of 52 |
| 2013 | 81.25-94.65 | 50/3/0 | +4.1% | -23.9 | 0 | 0 of 53 |
| 2014 | 80.98-94.34 | 34/12/5 | -2.0% | -12.4 | 0 | 5 of 51 |
| 2015 | 73.57-96.97 | 0/0/53 | +40.6% | +18.5 | 34 | 0 of 53 |
| 2016 | 73.12-103.92 | 0/0/52 | +84.4% | +46.4 | 52 | 0 of 52 |
| 2017 | 105.79-157.53 | 0/0/52 | +37.6% | +14.1 | 37 | 9 of 52 |
| 2018 | 133.00-171.49 | 39/3/10 | +16.5% | -1.2 | 21 | 32 of 52 |
| 2019 | 134.82-178.36 | 0/25/27 | +116.7% | +66.8 | 52 | 0 of 52 |
| 2020 | 111.63-270.70 | 0/5/48 | +99.0% | +70.0 | 53 | 0 of 53 |
| 2021 | 288.80-394.22 | 14/19/19 | +13.4% | +12.7 | 7 | 34 of 52 |
| 2022 | 297.70-445.61 | 19/17/16 | +6.8% | -26.1 | 0 | 21 of 52 |
| 2023 | 357.21-439.63 | 49/3/0 | +25.1% | -23.8 | 7 | 7 of 52 |
| 2024 | 346.03-465.90 | 4/29/18 | +60.2% | +21.8 | 49 | 15 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 288 | +13.2% | -21.1 | 20% |
| tier ACCUMULATE | 150 | +13.6% | -11.1 | 34% |
| tier WATCHLIST | 145 | +29.6% | +14.3 | 70% |
| tier AVOID | 303 | +54.3% | +31.8 | 90% |
| price below the EPP floor | 61 | +33.0% | -18.3 | 44% |
| price above the EPP floor | 825 | +27.1% | +9.0 | 55% |
| CHEAP on the highest EPS of the history | 312 | +12.6% | -21.1 | 19% |
| CHEAP on a lower EPS | 94 | +14.0% | -5.5 | 41% |
| label holds in every robustness variant | 519 | +34.1% | +13.2 | 60% |
| label changes in some variant | 367 | +15.6% | -3.7 | 47% |

- **The class did worse than a constant call.** CHEAP was right on 25% of its dates against 56% for calling every date CHEAP, RICH on 13% against 44%; only FAIR did slightly better (32% against 26%). The order is upside down: median two-year returns of +12.7% for CHEAP,
  +43.0% for FAIR and +54.5% for RICH.
- **The reason is the cycle in the EPS.** 312 of the 406 scored CHEAP dates use an EPS above every year of the history; 19% of them beat SPY. 279 of the 346 RICH dates use a lower one; 90% of them beat SPY. A low multiple marked high earnings and a high one low earnings.
- **CHEAP on a lower EPS did better, not well:** 41% of 94 dates beat SPY.
- **The tiers rank the wrong way too:** AVOID beat SPY on 90% of its dates, WATCHLIST 70%, ACCUMULATE 34%, BUY 20%.
- **No signal ranks the returns across all dates.** Ratio B (+0.40), the P/E percentile (+0.25), the EPP gap (+0.20), the adjusted gap (-0.46) and the proxy composite (-0.49) all have the wrong sign; the entry price is at -0.07. Inside single years the price measures are right in 14 of 17, but the dates
  of one year share their end prices, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **The EPP floor helped at one low only.** All 25 dates below it in 2008-2009 beat SPY; of the 36 since, two did.
- **A label that holds in every robustness variant was right less often** (13%) than one that changes (33%): agreement measures how far the price is from the thresholds, not whether the EPS is a normal one.
- **The kind** is DURABLE to 2024-12-06 and CYCLICAL from 2024-12-13, on the company's own words; the price state does not depend on it.
- **Not scored yet:** 104 RICH dates from 2024-12-27; the 52 with one year returned a median of +24.9%, and 35 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into DE's method:** (1) for a maker of farm machinery the multiple of the guided EPS reads the cycle backwards, so a mid-cycle EPS might belong beside it (a plain ten-year mean fails in late 2024, where profits had stepped up); (2) an EPS above every year of the history should lower the trust in a CHEAP, and an EPS far below the
  recent ones the trust in a RICH. Both come from about two and a half cycles of one stock.
