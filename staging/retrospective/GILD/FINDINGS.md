# GILD retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GILD weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never
feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README
section and firewall result were committed and pushed (0008e5fc91), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome`
copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2) was first seen there. Every date has its 6-month, 1-, 2- and
3-year horizons; the latest ends in December 2012, before the 2013 split. Gilead paid no dividend. The 15%/yr hurdle is +32.2% over two
years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/gild/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -19.4% | -39.9% to +11.6% | 0 | 12 | -11.5% | 12 |
| FY07E $1.26 (2008-01-04 to 2008-01-18) | 3 | -5.7% | -7.8% to -1.4% | 0 | 3 | -0.5% | 3 |
| FY08E $1.68 (2008-01-25 to 2008-12-26) | 49 | -21.8% | -39.9% to +11.6% | 0 | 9 | -12.2% | 9 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -5.7% | -7.8% to -1.4% | 0 | 3 | -0.5% | 3 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +0.6% | -12.8% to +11.6% | 0 | 9 | -3.6% | 9 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -31.2% | -36.6% to -11.7% | 0 | 0 | -15.1% | 0 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -35.5% | -39.9% to -3.0% | 0 | 0 | -14.9% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | -16.5% | -27.5% to -8.2% | 0 | 0 | -11.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -35.1% to +8.5%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | -13.2% | -30.5% to +0.6% | 0 | 0 | -15.4% | 0 |
| FY08E $1.68 (2009-01-02 to 2009-01-23) | 4 | -20.8% | -30.5% to -20.8% | 0 | 0 | -19.3% | 0 |
| FY09E $2.1 (2009-01-29 to 2009-12-31) | 49 | -12.9% | -26.0% to +0.6% | 0 | 0 | -15.1% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | -20.8% | -30.5% to -20.8% | 0 | 0 | -19.3% | 0 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | -10.1% | -26.0% to -5.2% | 0 | 0 | -16.9% | 0 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | -8.6% | -16.4% to -3.2% | 0 | 0 | -16.1% | 0 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | -14.4% | -19.3% to -10.6% | 0 | 0 | -15.0% | 0 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | -12.7% | -16.0% to +0.6% | 0 | 0 | -14.3% | 0 |
3y (53 dates with one): 10 of 53 cleared, 16 beat SPY; range -21.6% to +77.1%

## What the series shows

- **The CHEAP call failed.** The models said CHEAP and BUY on all 105 dates. No date cleared the hurdle over two years, and only 12
  "held", all in January to March 2008 and all by beating SPY through the crash. The two-year return ran from -39.9% to +11.6%.
- **Every date landed in the BEAR band.** Earnings kept growing (GAAP $2.82 in FY2009, Q4 2009 release) while the price went nowhere, so
  the multiple did the damage: the median of 2002-2009 that the scenarios return to was a growth-phase multiple.
- **2009 lagged a rebounding market by 22 to 106 points** over two years. The stock had held up in 2008 and had no crash to recover from.
- **Three years helped only the late dates.** 10 of the 53 dates of 2009, all from 2009-10-02 on, cleared the three-year hurdle; none of 2008's did.
- **A single class says nothing about timing.** With one class and one tier throughout, this series cannot test the ranking of dates.

## Hypotheses to test on other tickers or periods (not rules)

- A CHEAP reading that rests on a hyper-growth history (here an EPS CAGR of 64-85% as BULL) may carry little information; Ratio B near zero for
  two years was a sign of a stretched BULL case, not of safety.
- A median multiple taken from a company's fast-growth years may overstate the multiple it keeps once growth slows.
- The variants that moved the 2008 dates to FAIR or RICH (GAAP throughout, a later history start, no growth carried forward) would have
  been nearer the outcome in 2008, but none of them changed the 2009 calls. Choosing among them now would be tuning on the result.

One stock over two years, with overlapping two-year windows: these dates are close to one or two independent observations, not 105.

# GILD 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored after their build, validation outputs, README part, controls and firewall result
were committed and pushed (46843b732a), on 2026-12-22. The same warning applies: **labels and hypotheses**, never inputs. Every date has its
6-month, 1-, 2- and 3-year horizons; the latest ends in December 2016. Returns are adjusted for the 2013 split and include the dividends paid
from 2015. The tables come from `retro/generators/gild/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +48.2% | -4.9% to +103.4% | 34 | 37 | +27.1% | 37 |
| FY09E $2.1 (2010-01-08 to 2010-01-22) | 3 | -1.4% | -4.0% to +3.0% | 0 | 0 | -11.8% | 0 |
| FY10E $2.82 (2010-01-28 to 2010-12-31) | 49 | +57.1% | -4.9% to +103.4% | 34 | 37 | +28.0% | 37 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | -1.4% | -4.0% to +3.0% | 0 | 0 | -11.8% | 0 |
| latest print Q4 2009 (2010-01-28 to 2010-04-16) | 12 | +1.7% | -4.9% to +17.9% | 0 | 0 | -12.2% | 0 |
| latest print Q1 2010 (2010-04-22 to 2010-07-16) | 13 | +39.4% | +25.6% to +62.6% | 10 | 13 | +21.4% | 13 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +73.5% | +57.1% to +92.2% | 13 | 13 | +35.9% | 13 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +97.4% | +69.1% to +103.4% | 11 | 11 | +43.3% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +66.0% to +314.3%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +172.2% | +103.5% to +285.5% | 52 | 52 | +94.4% | 52 |
| FY10E $2.82 (2011-01-07 to 2011-01-21) | 3 | +105.0% | +103.5% to +105.0% | 3 | 3 | +52.1% | 3 |
| FY11E $3.32 (2011-01-27 to 2011-12-30) | 49 | +176.4% | +103.8% to +285.5% | 49 | 49 | +95.5% | 49 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +105.0% | +103.5% to +105.0% | 3 | 3 | +52.1% | 3 |
| latest print Q4 2010 (2011-01-27 to 2011-04-15) | 12 | +115.8% | +103.8% to +143.1% | 12 | 12 | +53.9% | 12 |
| latest print Q1 2011 (2011-04-21 to 2011-07-22) | 14 | +164.4% | +146.2% to +181.3% | 14 | 14 | +88.9% | 14 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +214.7% | +189.9% to +231.4% | 13 | 13 | +136.1% | 13 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +278.3% | +221.2% to +285.5% | 10 | 10 | +170.0% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +227.0% to +463.4%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +223.5% | +159.2% to +272.9% | 52 | 52 | +163.8% | 52 |
| FY11E $3.32 (2012-01-06 to 2012-01-27) | 4 | +230.5% | +223.7% to +242.4% | 4 | 4 | +154.8% | 4 |
| FY12E $3.55 (2012-02-03 to 2012-12-28) | 48 | +221.5% | +159.2% to +272.9% | 48 | 48 | +163.8% | 48 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +230.5% | +223.7% to +242.4% | 4 | 4 | +154.8% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-20) | 12 | +207.7% | +174.5% to +269.3% | 12 | 12 | +172.5% | 12 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +223.5% | +183.4% to +246.8% | 13 | 13 | +177.9% | 13 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +225.7% | +202.6% to +272.9% | 13 | 13 | +161.1% | 13 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +183.0% | +159.2% to +234.3% | 10 | 10 | +144.9% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +174.2% to +382.7%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-06) | 6 | +158.5% | +144.2% to +166.0% | 6 | 6 | +131.1% | 6 |
| class FAIR, legacy tier BUY (2013-02-15 to 2013-02-22) | 2 | +145.0% | +141.7% to +145.0% | 2 | 2 | +122.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-03-01 to 2013-03-15) | 2 | +138.3% | +120.5% to +138.3% | 2 | 2 | +114.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-03-08 to 2013-04-05) | 4 | +124.1% | +106.4% to +124.8% | 4 | 4 | +105.9% | 0 |
| class RICH, legacy tier AVOID (2013-04-12 to 2013-12-31) | 36 | +77.3% | +37.7% to +126.1% | 36 | 36 | +70.7% | 0 |
| class RICH, legacy tier WATCHLIST (2013-04-26 to 2013-06-28) | 3 | +133.9% | +101.8% to +146.2% | 3 | 3 | +100.6% | 0 |
| FY12E $3.55 (2013-01-04 to 2013-01-25) | 4 | +161.8% | +150.7% to +166.0% | 4 | 4 | +131.7% | 4 |
| FY12E $1.77 (2013-02-01 to 2013-02-01) | 1 | +158.5% | +158.5% to +158.5% | 1 | 1 | +125.7% | 1 |
| FY13E $1.64 (2013-02-06 to 2013-12-31) | 48 | +94.0% | +37.7% to +146.2% | 48 | 48 | +78.2% | 1 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +158.5% | +150.7% to +166.0% | 5 | 5 | +131.1% | 5 |
| latest print Q4 2012 (2013-02-06 to 2013-04-26) | 12 | +124.1% | +90.7% to +145.0% | 12 | 12 | +107.6% | 1 |
| latest print Q1 2013 (2013-05-03 to 2013-07-19) | 12 | +106.1% | +90.4% to +146.2% | 12 | 12 | +86.0% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-25) | 14 | +73.2% | +52.0% to +103.9% | 14 | 14 | +69.4% | 0 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +44.6% | +37.7% to +62.1% | 10 | 10 | +43.8% | 0 |
3y (53 dates with one): 27 of 53 cleared, 33 beat SPY; range -0.5% to +162.3%

## What 2010-2013 shows

- **The CHEAP call worked, after a late start.** It "held" on 147 of 162 dates and cleared the two-year hurdle on 144. The 15 misses
  are the first 15 dates, 2010-01-08 to 2010-04-16, bought at $44-49 before the stock fell to $32. From 2010-04-22 every CHEAP date held.
- **The size came late.** The median two-year return was +48% for 2010, +172% for 2011 and +224% for 2012. All 156 dates of 2010-2012
  also cleared the three-year hurdle.
- **The RICH call failed completely.** All 39 RICH dates of 2013 cleared the +32.2% hurdle and beat SPY over two years (+37.7% to +146.2%),
  and so did all 8 FAIR dates. AVOID was the wrong tier on all 36 of its dates.
- **The late RICH dates look better at three years.** Two-year returns shrink through 2013, from about +145% in June to +38% at year-end. At
  three years only 27 of the 53 dates cleared the hurdle, and the return of 2013-12-31 was -0.5%.
- **Why RICH failed:** the current-year EPS was FY12's $1.64, while earnings multiplied once the hepatitis C drugs were sold. No filing gave a figure
  for that, and method r2 has no input for a pipeline. The rule read a price that anticipated new earnings as a multiple on old ones.
- **Over six years the class followed the multiple, not the outcome:** CHEAP failed in 2008-2009, worked in 2010-2012 and RICH failed in 2013.

## Hypotheses from 2010-2013 to test on other tickers or periods (not rules)

- When no filing gives an EPS guide, a RICH reading on last year's EPS may carry little information for a company with a late-stage product
  close to launch. The dated evidence would be the filings' own phase 3 and submission dates.
- A CHEAP reading may need the multiple to be low against recent years too. In early 2010 the stock stood at 16-21x against a median
  of 25-26x that still held the growth years, and it fell to about 11x first.
- The variants that disagree with the main case do not separate good dates from bad ones here: they agree on the 2010 misses and on most of the
  RICH dates that failed.

One stock with overlapping windows and one large product launch behind most of the return: these 209 dates are a handful of independent
observations at best.

# GILD 2014-2017 (hindsight)

The 209 weekly dates from 2014-01-03 to 2017-12-29, scored after their build, validation outputs, README part, controls and firewall result
were committed and pushed (94459b4844), on 2026-12-22. The same warning applies: **labels and hypotheses**, never inputs. Every date has its
6-month, 1-, 2- and 3-year horizons; the latest ends in December 2020. Returns include the dividends paid from 2015. In the tables "FY15E
$7.35" means the EPS the rule used for that year, which is the last full year's. The tables come from
`retro/generators/gild/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-07-18) | 29 | +11.7% | -3.0% to +47.7% | 6 | 15 | +31.2% | 14 |
| class FAIR, legacy tier BUY (2014-07-25 to 2014-12-26) | 6 | -11.4% | -23.0% to +1.0% | 0 | 0 | +3.0% | 1 |
| class FAIR, legacy tier ACCUMULATE (2014-08-15 to 2014-12-19) | 10 | -24.7% | -28.5% to -17.7% | 0 | 0 | -12.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-08-29 to 2014-10-30) | 7 | -24.9% | -33.0% to -22.9% | 0 | 0 | -14.6% | 7 |
| FY13E $1.64 (2014-01-03 to 2014-01-31) | 5 | +18.8% | +4.5% to +37.9% | 1 | 4 | +35.8% | 1 |
| FY14E $1.81 (2014-02-06 to 2014-12-26) | 47 | -1.0% | -33.0% to +47.7% | 5 | 11 | +9.0% | 21 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +18.8% | +4.5% to +37.9% | 1 | 4 | +35.8% | 1 |
| latest print Q4 2013 (2014-02-06 to 2014-04-17) | 11 | +22.8% | +7.4% to +47.7% | 4 | 9 | +38.9% | 2 |
| latest print Q1 2014 (2014-04-24 to 2014-07-18) | 13 | +5.6% | -3.0% to +39.9% | 1 | 2 | +24.4% | 11 |
| latest print Q2 2014 (2014-07-25 to 2014-10-24) | 14 | -22.9% | -30.6% to +1.0% | 0 | 0 | -10.9% | 7 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | -26.9% | -33.0% to -18.1% | 0 | 0 | -17.4% | 1 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -29.4% to +5.5%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2015-01-02 to 2015-01-16) | 2 | -21.3% | -24.3% to -21.3% | 0 | 0 | -11.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-01-09 to 2015-01-30) | 3 | -28.8% | -30.1% to -22.7% | 0 | 0 | -21.7% | 0 |
| class CHEAP, legacy tier BUY (2015-02-05 to 2015-12-31) | 48 | -28.9% | -42.8% to -11.1% | 0 | 0 | -30.2% | 0 |
| FY14E $1.81 (2015-01-02 to 2015-01-30) | 5 | -24.3% | -30.1% to -21.3% | 0 | 0 | -18.7% | 0 |
| FY15E $7.35 (2015-02-05 to 2015-12-31) | 48 | -28.9% | -42.8% to -11.1% | 0 | 0 | -30.2% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | -24.3% | -30.1% to -21.3% | 0 | 0 | -18.7% | 0 |
| latest print Q4 2014 (2015-02-05 to 2015-04-24) | 12 | -28.9% | -32.6% to -24.5% | 0 | 0 | -21.0% | 0 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | -36.7% | -42.8% to -30.8% | 0 | 0 | -36.0% | 0 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | -20.0% | -33.8% to -11.1% | 0 | 0 | -33.0% | 0 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | -25.9% | -30.1% to -20.3% | 0 | 0 | -30.2% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -36.3% to -11.8%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-12-30) | 52 | -5.6% | -23.7% to +11.7% | 0 | 0 | -9.0% | 0 |
| FY15E $7.35 (2016-01-08 to 2016-01-29) | 4 | -7.1% | -18.8% to +11.7% | 0 | 0 | -21.0% | 0 |
| FY16E $11.9 (2016-02-04 to 2016-12-30) | 48 | -5.6% | -23.7% to +7.0% | 0 | 0 | -7.2% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | -7.1% | -18.8% to +11.7% | 0 | 0 | -21.0% | 0 |
| latest print Q4 2015 (2016-02-04 to 2016-04-22) | 12 | -6.0% | -23.7% to -1.2% | 0 | 0 | -17.7% | 0 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | -11.6% | -17.9% to -5.8% | 0 | 0 | -11.3% | 0 |
| latest print Q2 2016 (2016-07-27 to 2016-10-28) | 14 | +1.5% | -4.8% to +7.0% | 0 | 0 | -4.0% | 0 |
| latest print Q3 2016 (2016-11-03 to 2016-12-30) | 9 | -1.6% | -9.0% to +5.2% | 0 | 0 | +0.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -33.0% to +1.3%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-12-29) | 52 | -0.8% | -18.7% to +10.6% | 0 | 0 | -1.9% | 0 |
| FY16E $11.9 (2017-01-06 to 2017-02-03) | 5 | +2.8% | -3.8% to +3.6% | 0 | 0 | +0.6% | 0 |
| FY17E $9.94 (2017-02-09 to 2017-12-29) | 47 | -1.2% | -18.7% to +10.6% | 0 | 0 | -5.7% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +2.8% | -3.8% to +3.6% | 0 | 0 | +0.6% | 0 |
| latest print Q4 2016 (2017-02-09 to 2017-04-28) | 12 | +2.3% | -0.9% to +9.5% | 0 | 0 | +4.7% | 0 |
| latest print Q1 2017 (2017-05-04 to 2017-07-21) | 12 | +5.6% | -5.6% to +10.6% | 0 | 0 | +5.8% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | -14.3% | -18.7% to -3.6% | 0 | 0 | -18.3% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | -3.7% | -11.8% to -1.2% | 0 | 0 | -10.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 7 beat SPY; range -16.4% to +30.8%

## What 2014-2017 shows

- **The CHEAP call failed on every date.** From 2015-02-05 to 2017-12-29 the models said CHEAP and BUY 152 times. None cleared the two-year
  hurdle and none beat SPY: the two-year return ran from -42.8% to +11.7% (median -7.9%), 10 to 66 points behind the benchmark. At three years none
  cleared either, and 7 dates of March to May 2017 beat SPY.
- **Every CHEAP date landed in the BEAR band.** The multiple was low because earnings had peaked: FY15's $11.91 was followed by $9.94, and the guides of
  2016 and 2017 already pointed down. From February 2016 the models carried that decline into BASE and still read CHEAP, because the median multiple, the ten-year
  EPS CAGR and the EPP floor all came from the years before.
- **The RICH call of 2014 did better than it looks.** It held on 21 of 36 dates. The 15 misses are all from January to early May 2014, bought at $66-81
  before Sovaldi's sales were in the guide. From 2014-05-09 on every RICH date held.
- **It was right for a reason the model did not have.** RICH came from a multiple on FY13's $1.81, while earnings were quadrupling. A year later
  the stock was up on most of these dates; two years later much of that was gone.
- **FAIR was too kind:** 20 of its 21 dates lost money over two years (median -22.8%).
- **The robustness variants did not warn.** All eight agreed on every CHEAP date.
- **Over ten years the CHEAP class failed in 2008-2009, worked in 2010-2012 and failed in 2015-2017.** What the good years had and the others
  lacked was growth that was still to come, which no input of the method sees.

## Hypotheses from 2014-2017 to test on other tickers or periods (not rules)

- A CHEAP reading may carry little information when the company's own guide says that sales will fall. BASE growth below zero together with
  a multiple at or below its 15th percentile was true of every date from 2016-02-04 on.
- A BULL case from the ten-year EPS CAGR is misleading after one product has multiplied earnings. Ratio B near zero then says that the history holds a jump.
- The conservative case floors growth at 0%. For a company guiding down, that floor may hide the risk it is meant to show.
- The variants do not help to choose: every one leaves the 2015-2017 dates CHEAP. The failure lies in the shared design, not in one encoding.

One stock, one product cycle and overlapping windows: these 209 dates are a handful of independent observations at best.

# GILD 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored after their build, validation outputs, README part, controls and firewall result
were committed and pushed (2a51dc7be0), on 2026-12-22. The same warning applies: **labels and hypotheses**, never inputs. Every date has its 1-, 2-
and 3-year horizons. Returns include dividends. In the tables "FY18E $9.94" means the EPS the rule used for that year. The tables come from
`retro/generators/gild/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2018-01-05 to 2018-12-28) | 52 | -1.6% | -20.5% to +30.2% | 0 | 11 | -7.2% | 11 |
| FY17E $9.94 (2018-01-05 to 2018-02-02) | 5 | -16.3% | -20.5% to -6.2% | 0 | 0 | -19.1% | 0 |
| FY18E $9.94 (2018-02-08 to 2018-12-28) | 47 | -0.7% | -12.0% to +30.2% | 0 | 11 | -4.8% | 11 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | -16.3% | -20.5% to -6.2% | 0 | 0 | -19.1% | 0 |
| latest print Q4 2017 (2018-02-08 to 2018-04-27) | 12 | +3.1% | -10.3% to +16.9% | 0 | 6 | -12.1% | 6 |
| latest print Q1 2018 (2018-05-03 to 2018-07-20) | 12 | +13.9% | +5.6% to +30.2% | 0 | 5 | -2.2% | 5 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | -4.2% | -12.0% to +3.6% | 0 | 0 | -7.2% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | -3.2% | -9.8% to +1.9% | 0 | 0 | +1.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -13.2% to +31.0%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-02-01) | 5 | -0.6% | -4.2% to +6.5% | 0 | 0 | -0.1% | 0 |
| class RICH, legacy tier WATCHLIST (2019-02-06 to 2019-11-22) | 21 | +10.7% | +4.2% to +19.3% | 0 | 0 | +1.8% | 21 |
| class RICH, legacy tier AVOID (2019-03-01 to 2019-12-27) | 18 | +10.9% | +2.6% to +18.9% | 0 | 0 | -1.0% | 18 |
| class FAIR, legacy tier WATCHLIST (2019-05-31 to 2019-10-25) | 8 | +20.7% | +14.7% to +24.7% | 0 | 0 | +3.9% | 0 |
| FY18E $9.94 (2019-01-04 to 2019-02-01) | 5 | -0.6% | -4.2% to +6.5% | 0 | 0 | -0.1% | 0 |
| FY19E $4.17 (2019-02-06 to 2019-12-27) | 47 | +11.3% | +2.6% to +24.7% | 0 | 0 | +1.2% | 39 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | -0.6% | -4.2% to +6.5% | 0 | 0 | -0.1% | 0 |
| latest print Q4 2018 (2019-02-06 to 2019-04-26) | 12 | +7.2% | +2.6% to +14.7% | 0 | 0 | +3.9% | 12 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +10.8% | +4.9% to +14.7% | 0 | 0 | -1.1% | 12 |
| latest print Q2 2019 (2019-08-01 to 2019-10-18) | 12 | +16.8% | +10.0% to +24.7% | 0 | 0 | +2.1% | 6 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +14.7% | +9.3% to +18.9% | 0 | 0 | +1.7% | 9 |
3y (52 dates with one): 0 of 52 cleared, 9 beat SPY; range -0.9% to +46.7%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2020-01-03 to 2020-10-09) | 21 | -10.0% | -18.8% to +20.1% | 0 | 1 | -13.0% | 20 |
| class FAIR, legacy tier WATCHLIST (2020-01-17 to 2020-12-11) | 18 | +17.4% | -11.4% to +54.2% | 5 | 7 | +5.8% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-06 to 2020-12-24) | 3 | +1.8% | -1.3% to +58.6% | 1 | 1 | +0.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-02-21 to 2020-12-31) | 7 | +45.7% | -11.1% to +57.2% | 4 | 4 | +9.5% | 0 |
| class RICH, legacy tier AVOID (2020-04-17 to 2020-08-14) | 4 | -3.7% | -19.7% to +0.2% | 0 | 0 | -5.5% | 4 |
| FY19E $4.17 (2020-01-03 to 2020-01-31) | 5 | +19.4% | +17.4% to +22.8% | 0 | 0 | +7.8% | 2 |
| FY20E $5.35 (2020-02-06 to 2020-07-24) | 25 | -10.9% | -19.7% to +1.8% | 0 | 0 | -12.2% | 13 |
| FY20E $4.22 (2020-07-31 to 2020-12-31) | 23 | +15.9% | -5.9% to +58.6% | 10 | 13 | +3.8% | 13 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +19.4% | +17.4% to +22.8% | 0 | 0 | +7.8% | 2 |
| latest print Q4 2019 (2020-02-06 to 2020-04-24) | 12 | -11.1% | -19.7% to +1.8% | 0 | 0 | -7.2% | 4 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | -10.3% | -18.8% to -5.3% | 0 | 0 | -13.2% | 9 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +8.2% | -5.9% to +20.9% | 0 | 3 | -0.5% | 12 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +53.9% | +44.5% to +58.6% | 10 | 10 | +9.5% | 1 |
3y (53 dates with one): 3 of 53 cleared, 21 beat SPY; range +9.8% to +54.9%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2021-01-08 to 2021-09-24) | 12 | +20.6% | +12.8% to +48.9% | 4 | 12 | +9.6% | 5 |
| class CHEAP, legacy tier BUY (2021-02-05 to 2021-12-03) | 18 | +33.6% | +18.4% to +41.1% | 10 | 18 | +11.4% | 18 |
| class CHEAP, legacy tier ACCUMULATE (2021-05-07 to 2021-12-31) | 11 | +20.9% | +15.6% to +28.6% | 0 | 11 | +13.4% | 11 |
| class FAIR, legacy tier ACCUMULATE (2021-05-14 to 2021-10-01) | 11 | +22.0% | +17.6% to +25.3% | 0 | 11 | +11.6% | 4 |
| FY20E $4.22 (2021-01-08 to 2021-01-29) | 4 | +45.3% | +32.6% to +48.9% | 4 | 4 | +6.6% | 0 |
| FY21E $5.6 (2021-02-05 to 2021-12-31) | 22 | +31.8% | +15.6% to +41.1% | 9 | 22 | +10.8% | 22 |
| FY21E $5.1 (2021-04-30 to 2021-07-23) | 13 | +23.1% | +17.6% to +38.7% | 1 | 13 | +11.6% | 7 |
| FY21E $4.88 (2021-07-30 to 2021-10-22) | 13 | +17.9% | +12.8% to +24.4% | 0 | 13 | +11.5% | 9 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +45.3% | +32.6% to +48.9% | 4 | 4 | +6.6% | 0 |
| latest print Q4 2020 (2021-02-05 to 2021-04-23) | 12 | +37.0% | +28.9% to +41.1% | 9 | 12 | +9.3% | 12 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +23.1% | +17.6% to +38.7% | 1 | 13 | +11.6% | 7 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +17.9% | +12.8% to +24.4% | 0 | 13 | +11.5% | 9 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +20.1% | +15.6% to +31.9% | 0 | 10 | +14.8% | 10 |
3y (52 dates with one): 1 of 52 cleared, 15 beat SPY; range +7.2% to +53.1%

## What 2018-2021 shows

| Class | Dates | Median 2-yr total return | Median against SPY | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 89 | +6.6% | -4.0 pts | 11 | 41 | 41 |
| FAIR | 56 | +20.6% | +13.2 pts | 13 | 34 | 12 |
| RICH | 64 | +9.1% | -38.2 pts | 0 | 1 | 63 |

- **CHEAP was two different calls.** The 57 dates to 2019-02-01, on FY2016's $9.94, never cleared the two-year hurdle and beat SPY on 11 dates (-20.5% to
  +30.2%). The 29 dates of 2021, on the company's own GAAP range, all beat SPY and 10 cleared the hurdle.
- **RICH held on 63 of 64 dates,** in 2019 and 2020, when the stock lagged a rising market. It lost little in absolute terms (median +9.1%).
- **FAIR had the best median.** The class held on only 12 of 56 dates, mostly because the stock did better than FAIR says: the ten dates of late October to
  December 2020 (one of them CHEAP) returned +44.5% to +58.6% over two years.
- **The 2018 calls rest on an EPS three years of decline out of date.** The README part says so before any outcome: two frozen rules left $9.94 standing.
  FY2017 kept at $3.51 would have read RICH on 52 of those dates.
- **Nothing in 2018-2019 cleared the hurdle,** whatever its class: 104 dates.
- **Scenario landings:** 166 dates in the BASE band, 35 in BEAR, 8 in BULL.
- **Over the whole series** the CHEAP class failed in 2008-2009, worked in 2010-2012, failed from 2015 to early 2019 and worked in 2021.

## Hypotheses from 2018-2021 to test on other tickers or periods (not rules)

- A CHEAP reading that rests on an EPS older than the last reported year may carry little information. Count, on other tickers, the dates where an excluded
  latest year leaves an older and higher EPS standing.
- A GAAP EPS range from the company may make the class more reliable than a carried-over EPS: 2021 against 2018 here, but the market of each differed too.
- When the robustness variants disagree the class may still be useful: they disagreed on all but three dates of the RICH class's good record.
- The most negative reading of a year (acquired research in GAAP EPS) and the lowest prices came together in late 2020. One case, not a pattern.

One stock and overlapping windows: these 209 dates are a handful of independent observations at best.

# GILD 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored after their build, validation outputs, README part, controls and firewall result
were committed and pushed (bde6dc1da4), on 2026-12-22. The same warning applies: **labels and hypotheses**, never inputs. The 2-year horizon exists for the 155 dates
to 2024-12-20 and the 3-year one for the 103 dates to 2023-12-22; 2025 and 2026 have no 2-year result, and the last 1-year one is 2025-12-19's. Returns include
dividends. "FY24E $4.5" means the EPS the rule used for that year. The tables come from `retro/generators/gild/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2022-01-07 to 2022-01-14) | 2 | +28.6% | +25.2% to +28.6% | 0 | 2 | +11.2% | 2 |
| class CHEAP, legacy tier BUY (2022-01-21 to 2022-04-01) | 8 | +33.3% | +24.1% to +40.1% | 4 | 8 | +30.4% | 8 |
| class RICH, legacy tier ACCUMULATE (2022-02-03 to 2022-02-03) | 1 | +26.7% | +26.7% to +26.7% | 0 | 1 | +21.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-02-11 to 2022-02-11) | 1 | +28.2% | +28.2% to +28.2% | 0 | 1 | +27.1% | 1 |
| class FAIR, legacy tier BUY (2022-03-04 to 2022-04-22) | 4 | +21.0% | +17.1% to +26.4% | 0 | 3 | +25.1% | 4 |
| class RICH, legacy tier AVOID (2022-04-29 to 2022-12-30) | 36 | +21.2% | +9.4% to +45.7% | 10 | 2 | +17.5% | 26 |
| FY21E $5.6 (2022-01-07 to 2022-01-28) | 4 | +28.6% | +24.1% to +36.1% | 1 | 4 | +15.0% | 4 |
| FY22E $4.95 (2022-02-03 to 2022-04-22) | 12 | +28.2% | +17.1% to +40.1% | 3 | 11 | +28.4% | 11 |
| FY22E $3.25 (2022-04-29 to 2022-07-29) | 14 | +19.7% | +9.4% to +40.1% | 1 | 1 | +21.9% | 13 |
| FY22E $3.1 (2022-08-04 to 2022-10-21) | 12 | +36.0% | +23.1% to +45.7% | 9 | 1 | +16.1% | 3 |
| FY22E $3.45 (2022-10-28 to 2022-12-30) | 10 | +14.3% | +9.8% to +26.0% | 0 | 0 | -9.1% | 10 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +28.6% | +24.1% to +36.1% | 1 | 4 | +15.0% | 4 |
| latest print Q4 2021 (2022-02-03 to 2022-04-22) | 12 | +28.2% | +17.1% to +40.1% | 3 | 11 | +28.4% | 11 |
| latest print Q1 2022 (2022-04-29 to 2022-07-29) | 14 | +19.7% | +9.4% to +40.1% | 1 | 1 | +21.9% | 13 |
| latest print Q2 2022 (2022-08-04 to 2022-10-21) | 12 | +36.0% | +23.1% to +45.7% | 9 | 1 | +16.1% | 3 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +14.3% | +9.8% to +26.0% | 0 | 0 | -9.1% | 10 |
3y (52 dates with one): 45 of 52 cleared, 42 beat SPY; range +39.3% to +112.8%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 50 | +53.2% | +10.5% to +74.4% | 42 | 32 | +23.0% | 8 |
| class FAIR, legacy tier WATCHLIST (2023-03-10 to 2023-03-17) | 2 | +55.1% | +53.1% to +55.1% | 2 | 2 | +6.6% | 2 |
| FY22E $3.45 (2023-01-06 to 2023-01-27) | 4 | +18.0% | +10.5% to +21.1% | 0 | 0 | -6.8% | 4 |
| FY23E $5.5 (2023-02-03 to 2023-04-21) | 12 | +41.1% | +17.1% to +55.1% | 8 | 6 | +0.9% | 6 |
| FY23E $4.95 (2023-04-28 to 2023-07-28) | 14 | +47.7% | +36.6% to +58.5% | 14 | 10 | +17.0% | 0 |
| FY23E $4.67 (2023-08-04 to 2023-11-03) | 14 | +58.6% | +53.4% to +66.2% | 14 | 10 | +34.4% | 0 |
| FY23E $4.65 (2023-11-09 to 2023-12-29) | 8 | +66.8% | +56.9% to +74.4% | 8 | 8 | +40.2% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +18.0% | +10.5% to +21.1% | 0 | 0 | -6.8% | 4 |
| latest print Q4 2022 (2023-02-03 to 2023-04-21) | 12 | +41.1% | +17.1% to +55.1% | 8 | 6 | +0.9% | 6 |
| latest print Q1 2023 (2023-04-28 to 2023-07-28) | 14 | +47.7% | +36.6% to +58.5% | 14 | 10 | +17.0% | 0 |
| latest print Q2 2023 (2023-08-04 to 2023-11-03) | 14 | +58.6% | +53.4% to +66.2% | 14 | 10 | +34.4% | 0 |
| latest print Q3 2023 (2023-11-09 to 2023-12-29) | 8 | +66.8% | +56.9% to +74.4% | 8 | 8 | +40.2% | 0 |
3y (51 dates with one): 49 of 52 cleared, 39 beat SPY; range +48.3% to +149.1%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 43 | +93.8% | +49.2% to +119.0% | 43 | 42 | +61.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2024-02-08 to 2024-02-23) | 3 | +115.1% | +112.2% to +125.2% | 3 | 3 | +59.1% | 0 |
| class RICH, legacy tier WATCHLIST (2024-03-01 to 2024-04-19) | 5 | +113.4% | +97.6% to +115.6% | 5 | 5 | +73.3% | 0 |
| FY23E $4.65 (2024-01-05 to 2024-02-02) | 5 | +50.2% | +49.2% to +93.8% | 5 | 4 | +33.9% | 0 |
| FY24E $5.35 (2024-02-08 to 2024-04-19) | 11 | +112.2% | +91.9% to +125.2% | 11 | 11 | +62.7% | 0 |
| FY24E $4.5 (2024-04-26 to 2024-12-20) | 35 | +94.6% | +76.1% to +119.0% | 35 | 35 | +66.3% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | +50.2% | +49.2% to +93.8% | 5 | 4 | +33.9% | 0 |
| latest print Q4 2023 (2024-02-08 to 2024-04-19) | 11 | +112.2% | +91.9% to +125.2% | 11 | 11 | +62.7% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-08-02) | 15 | +101.5% | +76.1% to +119.0% | 15 | 15 | +87.3% | 0 |
| latest print Q2 2024 (2024-08-09 to 2024-11-01) | 13 | +88.2% | +78.7% to +99.9% | 13 | 13 | +58.8% | 0 |
| latest print Q3 2024 (2024-11-08 to 2024-12-20) | 7 | +91.6% | +76.1% to +98.1% | 7 | 7 | +54.2% | 0 |
3y: none yet

## 2025 and 2026 (103 dates, 1-year results only)

The 51 dates of 2025 with a 1-year result (to 2025-12-19), all RICH: median +31.8% (+14.1% to +62.1%), 49 cleared 15%, 37 beat SPY. No date of 2026 has one yet.

## What 2022-2026 shows

| Class | Dates with 2 years | Median 2-yr total return | Median against SPY | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 10 | +32.1% | +15.3 pts | 4 | 10 | 10 |
| FAIR | 10 | +53.1% | +6.3 pts | 5 | 9 | 7 |
| RICH | 135 | +55.1% | +6.0 pts | 100 | 82 | 34 |

- **RICH, the class of 239 of the 259 dates, was wrong most of the time.** It held on 26 of 37 dates of 2022, 8 of 50 of 2023 and none of 48 of 2024. The stock went from
  $64-97 in 2024 to $121-177 in 2026 while the models read it as dear on every date from March 2024.
- **The most confident reading did no better than the close ones.** RICH held on 28 of the 106 dates where all eight variants agreed and on 6 of the 29 where they did not.
- **CHEAP held on all ten dates,** January to April 2022, a period of falling markets (every one beat SPY, four cleared the hurdle). They are one or two independent cases.
- **March 2024 changed class without news.** FY2013 leaving the ten years turned FAIR into RICH at 13.5x, and the eight dates of March and April to 2024-04-19 returned +91.9% to
  +115.6% over two years.
- **Scenario landings:** 95 dates in the BULL band, 43 in XBULL, 17 in BASE, none in BEAR.
- **Why, as far as the models show:** BULL was held at BASE's +1.5% to +8.6% a year, because EPS measured from 2014-2016's hepatitis C peak shows no growth, and the exit multiple was
  the stock's own past median (15-17x) while the market paid 16.6-26.1x from November 2024.
- **Over the whole series** (887 dates with a 2-year result) CHEAP has the worst median, +0.4% and 20.3 points behind SPY; FAIR +17.9% and RICH +36.6% are ahead of it by 4.8 and 0.3
  points. For this stock the class did not rank returns.

## Hypotheses from 2022-2026 to test on other tickers or periods (not rules)

- A ten-year EPS history that opens on a product's peak may make every later date look dear. Count, on other tickers, the dates whose BULL is held at BASE's rate by a falling
  first-to-last EPS.
- A class that changes because a year leaves the window, with no news that week, may carry little information. March 2024 here; count the others.
- For a company whose GAAP EPS holds large deal charges, a non-GAAP series without them may rank dates better. The one run here (31 classes moved) still read RICH from March 2024.
- Agreement of the robustness variants may measure distance from the thresholds, not reliability.

One stock and overlapping windows: the 155 scored dates are one or two independent two-year periods, and 2024-2026 was one large rise.
