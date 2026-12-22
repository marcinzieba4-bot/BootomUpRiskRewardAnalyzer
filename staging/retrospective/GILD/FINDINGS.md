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
