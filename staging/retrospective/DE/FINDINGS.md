# DE retrospective findings (hindsight)

Three parts: 2008-2009 (105 dates, below), 2010-2013 (209 dates, after it) and 2014-2017 (208 dates, at the end). On 2026-12-23 the company's own EPS for 2006 and 2009 replaced GAAP in the 2008-2009 models (887d14a0c, a fact correction): no class,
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
