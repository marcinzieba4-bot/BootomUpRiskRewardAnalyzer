# AMZN retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 AMZN weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were committed and pushed
(f866dc04f, e48120c30, 1f7b20ec2). The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should
miss both, FAIR should land within 15 points of SPY. The year tables come from `retro/generators/amzn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-02-01 to 2008-12-26) | 20 | +75.3% | +51.8% to +252.6% | 20 | 20 | +50.2% | 20 |
| class CHEAP, legacy tier BUY (2008-02-29 to 2008-12-12) | 15 | +225.1% | +51.6% to +335.2% | 15 | 15 | +156.3% | 15 |
| class FAIR, legacy tier ACCUMULATE (2008-04-04 to 2008-10-31) | 8 | +71.5% | +52.3% to +188.7% | 8 | 8 | +39.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2008-08-08 to 2008-08-29) | 4 | +56.7% | +44.3% to +59.4% | 4 | 4 | +47.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-09-19 to 2008-09-19) | 1 | +83.1% | +83.1% to +83.1% | 1 | 1 | +54.0% | 1 |
| FY07E $0.45 (FY06's) (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| FY08E $1.12 (FY07's) (2008-02-01 to 2008-12-26) | 48 | +77.5% | +44.3% to +335.2% | 48 | 48 | +50.8% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| latest print Q4 2007 (2008-02-01 to 2008-04-18) | 12 | +78.1% | +59.0% to +101.1% | 12 | 12 | +38.0% | 10 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +62.1% | +51.6% to +77.6% | 13 | 13 | +43.3% | 8 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +75.3% | +44.3% to +225.1% | 13 | 13 | +54.9% | 9 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +252.6% | +188.7% to +335.2% | 10 | 10 | +170.1% | 9 |

Three years: all 52 dates cleared the hurdle and beat SPY (+108.2% to +424.4%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2009-01-02 to 2009-02-27) | 5 | +231.1% | +164.4% to +265.9% | 5 | 5 | +152.5% | 5 |
| class CHEAP, legacy tier BUY (2009-01-23 to 2009-03-06) | 5 | +192.0% | +178.3% to +250.4% | 5 | 5 | +141.5% | 5 |
| class FAIR, legacy tier ACCUMULATE (2009-03-13 to 2009-03-27) | 3 | +142.5% | +131.3% to +144.9% | 3 | 3 | +114.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-04-03 to 2009-09-11) | 18 | +150.0% | +110.5% to +181.2% | 18 | 18 | +110.7% | 0 |
| class RICH, legacy tier AVOID (2009-04-24 to 2009-12-31) | 22 | +115.1% | +28.0% to +165.1% | 20 | 22 | +82.5% | 0 |
| FY08E $1.12 (FY07's) (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| FY09E $1.49 (FY08's) (2009-01-30 to 2009-12-31) | 49 | +140.8% | +28.0% to +199.2% | 47 | 49 | +100.7% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +164.4% | +130.4% to +199.2% | 12 | 12 | +118.1% | 6 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +148.0% | +115.1% to +181.2% | 13 | 13 | +99.2% | 0 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +147.0% | +110.5% to +166.3% | 13 | 13 | +106.9% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +43.9% | +28.0% to +98.1% | 9 | 11 | +48.8% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+70.4% to +267.5%).

## What the labels suggest (hypotheses only)

- **Nearly every date was a good entry, whatever the class.** 103 of 105 dates cleared the two-year hurdle and all 105 beat SPY (median return +121.8%). So the call "held" on
  every CHEAP date (46 of 46) and on no FAIR (0 of 33) or RICH (0 of 26) date. That says how the stock did, not that the classes worked.
- **CHEAP did not beat FAIR.** Median two-year returns: CHEAP +127.3%, FAIR +137.6%, RICH +82.9%. RICH was the weakest group, but even it beat SPY by a median 69 points.
- **RICH hid two different situations.** In January 2008 it rested on FY2006's $0.45; one print later the EPS in force was $1.12. In 2009 it rested on FY2008's $1.49, a completed
  year's EPS under a stock priced on growth. The two dates that missed the hurdle are the last two (2009-12-24 and 2009-12-31, 90-93x).
- **The multiple ranked returns, the composite did not.** Rank correlation with the two-year return: P/E -0.91, adjusted gap +0.32, proxy composite -0.35. The best entries
  were October 2008 to January 2009 at 34-51x. Neighbouring weeks overlap, so this is close to one episode, not 105 tests.
- **A CHEAP call was no protection on the way.** Dates to August 2008 later drew down 57-61% (low of $35.03 on 2008-11-20), most of them CHEAP or FAIR.
- **Dates on which all robustness variants agreed held less often** (5 of 21; 16 of them are RICH) than dates with two states (38 of 56). Dates with three states held on 3 of 28.
- **Landing.** The two-year price fell nearest BULL on 58 dates, BASE on 25 and XBULL on 22, never BEAR. BEAR's -43.9% a year comes from FY2004's tax benefit leaving the base.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile that `retro_tool outcome` copies into each file. Label only.

# 2010-2013 (209 dates)

Scored on 2026-12-23, after the range's build, validation outputs, README section and firewall result were committed and pushed. Same definitions as above; the tables come from
`retro/generators/amzn/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 17 | +40.7% | +36.2% to +66.5% | 17 | 17 | +28.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-29 to 2010-08-27) | 23 | +77.0% | +39.8% to +100.3% | 23 | 23 | +64.5% | 23 |
| class RICH, legacy tier ACCUMULATE (2010-03-12 to 2010-04-30) | 3 | +50.2% | +39.1% to +69.1% | 3 | 3 | +47.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-04-01 to 2010-04-01) | 1 | +53.6% | +53.6% to +53.6% | 1 | 1 | +51.0% | 0 |
| class RICH, legacy tier WATCHLIST (2010-04-09 to 2010-10-01) | 7 | +64.0% | +30.5% to +80.5% | 5 | 7 | +41.5% | 0 |
| class CHEAP, legacy tier BUY (2010-07-02 to 2010-07-02) | 1 | +110.1% | +110.1% to +110.1% | 1 | 1 | +87.1% | 1 |
| FY09E $1.49 (FY08's) (2010-01-08 to 2010-01-22) | 3 | +40.3% | +36.8% to +57.2% | 3 | 3 | +54.5% | 0 |
| FY10E $2.04 (FY09's) (2010-01-29 to 2010-12-31) | 49 | +58.5% | +30.5% to +110.1% | 47 | 49 | +51.0% | 24 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +40.3% | +36.8% to +57.2% | 3 | 3 | +54.5% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-16) | 12 | +51.3% | +30.5% to +59.9% | 11 | 12 | +53.0% | 7 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +77.0% | +31.1% to +110.1% | 12 | 13 | +64.0% | 11 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +80.5% | +48.3% to +100.3% | 13 | 13 | +50.2% | 6 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +39.4% | +36.2% to +44.2% | 11 | 11 | +23.1% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+85.1% to +160.0%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-11-11) | 8 | +44.7% | +23.7% to +65.7% | 6 | 5 | +19.5% | 2 |
| class FAIR, legacy tier WATCHLIST (2011-01-28 to 2011-04-15) | 8 | +49.7% | +45.2% to +61.4% | 8 | 8 | +34.8% | 0 |
| class RICH, legacy tier WATCHLIST (2011-02-11 to 2011-12-09) | 31 | +40.5% | +29.4% to +106.5% | 28 | 24 | +26.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-03-18 to 2011-12-30) | 4 | +127.3% | +59.4% to +127.3% | 4 | 4 | +66.5% | 4 |
| class FAIR, legacy tier ACCUMULATE (2011-08-19 to 2011-08-19) | 1 | +59.6% | +59.6% to +59.6% | 1 | 1 | +47.2% | 1 |
| FY10E $2.04 (FY09's) (2011-01-07 to 2011-01-21) | 3 | +44.7% | +44.5% to +53.4% | 3 | 3 | +19.5% | 0 |
| FY11E $2.53 (FY10's) (2011-01-28 to 2011-12-30) | 49 | +44.6% | +23.7% to +127.3% | 44 | 39 | +29.7% | 7 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +44.7% | +44.5% to +53.4% | 3 | 3 | +19.5% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +47.8% | +35.9% to +61.4% | 13 | 13 | +32.3% | 1 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +34.8% | +29.4% to +50.7% | 10 | 13 | +24.6% | 0 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +39.4% | +23.7% to +59.6% | 11 | 3 | +24.3% | 3 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +100.1% | +63.0% to +127.3% | 10 | 10 | +50.1% | 3 |

Three years: 37 of 52 dates cleared the hurdle and 31 beat SPY (+25.0% to +134.1%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-01-27) | 3 | +109.3% | +97.7% to +115.6% | 3 | 3 | +59.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-13 to 2012-01-13) | 1 | +119.1% | +119.1% to +119.1% | 1 | 1 | +69.4% | 1 |
| class RICH, legacy tier AVOID (2012-02-02 to 2012-12-28) | 48 | +38.7% | +16.7% to +102.0% | 34 | 15 | +47.6% | 14 |
| FY11E $2.53 (FY10's) (2012-01-06 to 2012-01-27) | 4 | +115.6% | +97.7% to +119.1% | 4 | 4 | +64.1% | 1 |
| FY12E $1.37 (FY11's) (2012-02-02 to 2012-12-28) | 48 | +38.7% | +16.7% to +102.0% | 34 | 15 | +47.6% | 14 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +115.6% | +97.7% to +119.1% | 4 | 4 | +64.1% | 1 |
| latest print Q4 2011 (2012-02-02 to 2012-04-20) | 12 | +95.8% | +65.4% to +102.0% | 12 | 12 | +72.1% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +46.7% | +28.4% to +58.5% | 12 | 3 | +50.8% | 1 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +30.7% | +24.8% to +38.3% | 6 | 0 | +39.0% | 7 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +31.4% | +16.7% to +45.5% | 4 | 0 | +41.9% | 6 |

Three years: 51 of 52 dates cleared the hurdle and 49 beat SPY (+51.6% to +189.6%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +63.9% | +6.8% to +88.2% | 49 | 47 | +23.9% | 4 |
| FY12E $1.37 (FY11's) (2013-01-04 to 2013-01-25) | 4 | +10.8% | +6.8% to +19.1% | 0 | 0 | +23.1% | 4 |
| FY13E $1.37 (FY11's) (2013-01-31 to 2013-12-31) | 49 | +64.8% | +33.5% to +88.2% | 49 | 47 | +24.2% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +10.8% | +6.8% to +19.1% | 0 | 0 | +23.1% | 4 |
| latest print Q4 2012 (2013-01-31 to 2013-04-19) | 12 | +43.1% | +33.5% to +46.8% | 12 | 10 | +22.9% | 0 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +58.2% | +44.2% to +74.7% | 13 | 13 | +27.1% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +73.5% | +65.9% to +86.6% | 13 | 13 | +25.1% | 0 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +72.8% | +64.8% to +88.2% | 11 | 11 | +17.5% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+86.3% to +173.2%).

## What the 2010-2013 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Median vs SPY | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP, all | 29 | +80.2% | +51.7 points | 29 | 29 | 29 |
| FAIR, all | 13 | +59.1% | +29.9 points | 13 | 13 | 1 |
| RICH, all | 167 | +44.5% | +17.2 points | 142 | 118 | 20 |
| RICH, to 2012-01-27 | 66 | +41.4% | +17.5 points | 59 | 56 | 2 |
| RICH, from 2012-02-02 (on FY2011's $1.37) | 101 | +50.9% | +7.9 points | 83 | 62 | 18 |

- **The classes ranked the returns, unlike in 2008-2009.** CHEAP beat FAIR and FAIR beat RICH, on the median return and against SPY. All 29 CHEAP dates cleared the hurdle and beat SPY.
- **The RICH call itself was mostly wrong.** It held on 20 of 167 dates: the stock still returned a median +44.5% over two years. RICH meant a smaller gain, not a loss: no date of the range lost
  money over two years (lowest +6.8%).
- **The ranking worked only while the EPS in force meant something.** To January 2012 the P/E ranked the two-year return at -0.57 and the adjusted gap at +0.69 (108 dates). From February 2012,
  on $1.37, they rank at +0.17 and -0.15 (101 dates), and all 101 dates carry one class. A completed year's EPS under a company spending its margin away gives no signal.
- **The weak entries form one block.** The 49 dates that failed to beat SPY all fall between 2011-08-12 and 2013-03-01, and most of the 25 that missed the hurdle between September 2012 and January 2013. Their
  two-year windows end in 2013 to early 2015. The dates just after, from 2013-03-08, all beat SPY.
- **Drawdown.** 183 of 209 dates fell more than 25% from a peak inside two years, never more than 29.8%.
- **Landing.** The two-year price fell nearest BULL on 134 dates, XBULL on 39 and BASE on 36, never BEAR.
- **Robustness.** Calls held on 20 of 133 dates where all variants agreed, 26 of 60 with two states and 4 of 16 with three. Agreement was not a sign of a better call.
- **Few independent tests.** Neighbouring weeks overlap by almost their whole window: this is a handful of episodes of one stock.
- **The kind held:** DURABLE then and in the 2026 profile (risk 2, now 1). Label only.

# 2014-2017 (208 dates)

Scored on 2026-12-23, after the range's build, validation outputs, README section and firewall result were committed and pushed. Same definitions as above; the tables come from
`retro/generators/amzn/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +123.0% | +39.1% to +192.0% | 51 | 51 | +82.6% | 0 |
| FY13E $1.37 (FY11's) (2014-01-10 to 2014-01-24) | 3 | +52.7% | +42.7% to +53.9% | 3 | 3 | +23.0% | 0 |
| FY14E $0.59 (FY13's) (2014-01-31 to 2014-12-26) | 48 | +126.4% | +39.1% to +192.0% | 48 | 48 | +88.0% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +52.7% | +42.7% to +53.9% | 3 | 3 | +23.0% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-17) | 12 | +54.3% | +39.1% to +92.6% | 12 | 12 | +45.5% | 0 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | +120.2% | +105.2% to +138.7% | 13 | 13 | +79.6% | 0 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +133.9% | +123.0% to +170.3% | 13 | 13 | +96.5% | 0 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +147.3% | +119.3% to +192.0% | 10 | 10 | +125.9% | 0 |

Three years: all 51 dates cleared the hurdle and beat SPY (+100.1% to +295.9%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +115.8% | +61.3% to +181.1% | 53 | 53 | +82.9% | 0 |
| FY14E $0.59 (FY13's) (2015-01-02 to 2015-01-23) | 4 | +168.4% | +143.1% to +181.1% | 4 | 4 | +136.6% | 0 |
| FY15E $0.59 (FY13's) (2015-01-30 to 2015-12-31) | 49 | +103.9% | +61.3% to +140.2% | 49 | 49 | +75.5% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +168.4% | +143.1% to +181.1% | 4 | 4 | +136.6% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-17) | 12 | +128.5% | +115.8% to +140.2% | 12 | 12 | +101.6% | 0 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +124.7% | +103.9% to +136.9% | 13 | 13 | +88.3% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +84.7% | +76.3% to +96.2% | 13 | 13 | +65.2% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +75.8% | +61.3% to +82.6% | 11 | 11 | +43.2% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+102.8% to +348.8%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +137.7% | +81.1% to +184.7% | 52 | 52 | +84.5% | 0 |
| FY15E $0.59 (FY13's) (2016-01-08 to 2016-01-22) | 3 | +122.6% | +105.4% to +128.9% | 3 | 3 | +66.6% | 0 |
| FY16E $1.25 (FY15's) (2016-01-29 to 2016-12-30) | 49 | +138.0% | +81.1% to +184.7% | 49 | 49 | +84.5% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +122.6% | +105.4% to +128.9% | 3 | 3 | +66.6% | 0 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +160.8% | +128.6% to +184.7% | 13 | 13 | +89.1% | 0 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +134.6% | +124.0% to +146.5% | 13 | 13 | +73.7% | 0 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +139.5% | +115.4% to +160.6% | 13 | 13 | +83.1% | 0 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +111.6% | +81.1% to +131.7% | 10 | 10 | +114.8% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+106.4% to +230.4%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-07-21) | 28 | +97.9% | +76.3% to +110.9% | 28 | 28 | +91.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-02-03 to 2017-09-22) | 4 | +87.9% | +85.1% to +100.7% | 4 | 4 | +88.2% | 0 |
| class RICH, legacy tier WATCHLIST (2017-07-28 to 2017-12-29) | 20 | +72.7% | +47.2% to +90.5% | 20 | 20 | +74.8% | 0 |
| FY16E $1.25 (FY15's) (2017-01-06 to 2017-01-27) | 4 | +100.8% | +97.9% to +109.8% | 4 | 4 | +105.5% | 0 |
| FY17E $4.90 (FY16's) (2017-02-03 to 2017-12-29) | 48 | +89.3% | +47.2% to +110.9% | 48 | 48 | +81.3% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +100.8% | +97.9% to +109.8% | 4 | 4 | +105.5% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-21) | 12 | +100.9% | +90.1% to +108.7% | 12 | 12 | +98.2% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +94.7% | +76.3% to +110.9% | 13 | 13 | +79.7% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +85.1% | +72.7% to +90.5% | 13 | 13 | +81.4% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +54.9% | +47.2% to +61.2% | 10 | 10 | +52.9% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+112.1% to +257.7%).

## What the 2014-2017 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Median vs SPY | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| FAIR, all | 4 | +87.9% | +64.2 points | 4 | 4 | 0 |
| RICH, all | 204 | +115.8% | +88.7 points | 204 | 204 | 0 |

- **Every call was wrong.** The model called the stock RICH on 204 of 208 dates. All 208 cleared the two-year hurdle and beat SPY (lowest two-year return +39.1%), so no RICH and no FAIR call held.
- **A completed year's EPS says little here.** The range rests on $0.59, $1.25 and $4.90 while gross margin rises on every print. The multiple measures how little of that reached the year's EPS, not what the
  stock was worth. The same was seen from February 2012; it now covers six years and four different bases.
- **With one class on nearly every date there is nothing to rank by class.** The tiers ranked the wrong way: AVOID returned a median +120.5% and WATCHLIST +77.3%, because WATCHLIST appears only once FY2016's
  $4.90 is in force, at higher prices.
- **Price ranked returns weakly over the range (-0.41) and strongly inside 2017 (-0.77).** The adjusted gap ranked at +0.64 to 2017-01-27 (160 dates), at -0.42 after (48 dates) and at +0.03 over all: it changes
  sign with the EPS base, so it is not usable across a base change.
- **The loss-year rule mattered, but not in the direction of a better call for 2014-2016.** Keeping 2014's days at $0.59 would have made 38 dates CHEAP, all in 2017. That is one episode, decided by the
  accident of a small EPS in the window, and no reason to change the rule.
- **Drawdown.** 161 of 208 dates fell more than 25% from a peak inside two years, 34.1% at most.
- **Landing.** The two-year price fell nearest XBULL on 156 dates and BULL on 52, never BASE or BEAR.
- **Few independent tests.** Neighbouring weeks overlap by almost their whole window, and the four years are one long rise of one stock.
- **The kind held:** DURABLE then and in the 2026 profile (risk 2, now 1). Label only.

# 2018-2021 (209 dates)

Scored on 2026-12-23, after the range's build, validation outputs, README section and firewall result were committed and pushed. Same definitions as above; the tables come from
`retro/generators/amzn/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2018-01-05 to 2018-12-28) | 30 | +54.1% | +7.5% to +122.2% | 25 | 30 | +22.5% | 0 |
| class RICH, legacy tier AVOID (2018-01-12 to 2018-11-30) | 17 | +68.8% | +32.8% to +95.2% | 17 | 17 | +15.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2018-02-02 to 2018-02-02) | 1 | +40.5% | +40.5% to +40.5% | 1 | 1 | +26.6% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-09 to 2018-04-13) | 3 | +51.6% | +42.2% to +55.2% | 3 | 3 | +32.2% | 3 |
| class FAIR, legacy tier WATCHLIST (2018-12-21 to 2018-12-21) | 1 | +132.8% | +132.8% to +132.8% | 1 | 1 | +92.0% | 0 |
| FY17E $4.90 (FY16's) (2018-01-05 to 2018-01-26) | 4 | +44.3% | +32.8% to +52.5% | 4 | 4 | +39.2% | 0 |
| FY18E $6.15 (FY17's) (2018-02-02 to 2018-12-28) | 48 | +58.5% | +7.5% to +132.8% | 43 | 48 | +21.2% | 4 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +44.3% | +32.8% to +52.5% | 4 | 4 | +39.2% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +40.5% | +7.5% to +56.7% | 7 | 12 | +26.3% | 4 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +51.3% | +46.5% to +78.7% | 13 | 13 | +17.2% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +69.0% | +54.6% to +92.5% | 13 | 13 | +14.8% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +96.5% | +80.4% to +132.8% | 10 | 10 | +58.9% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+65.5% to +161.9%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2019-01-04 to 2019-01-04) | 1 | +102.3% | +102.3% to +102.3% | 1 | 1 | +70.7% | 0 |
| class RICH, legacy tier AVOID (2019-01-11 to 2019-01-25) | 3 | +89.8% | +83.0% to +97.2% | 3 | 3 | +65.3% | 0 |
| class CHEAP, legacy tier BUY (2019-02-01 to 2019-12-27) | 48 | +84.9% | +68.8% to +109.2% | 48 | 48 | +77.2% | 48 |
| FY18E $6.15 (FY17's) (2019-01-04 to 2019-01-25) | 4 | +97.2% | +83.0% to +102.3% | 4 | 4 | +65.4% | 0 |
| FY19E $20.14 (FY18's) (2019-02-01 to 2019-12-27) | 48 | +84.9% | +68.8% to +109.2% | 48 | 48 | +77.2% | 48 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +97.2% | +83.0% to +102.3% | 4 | 4 | +65.4% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | +83.4% | +72.7% to +109.2% | 12 | 12 | +71.5% | 12 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +80.7% | +68.8% to +84.9% | 13 | 13 | +66.7% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +87.4% | +82.7% to +97.4% | 13 | 13 | +82.6% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +95.4% | +81.5% to +104.6% | 10 | 10 | +86.9% | 10 |

Three years: 19 of 52 dates cleared the hurdle and 28 beat SPY (-11.2% to +112.7%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | -13.8% | -48.4% to +81.8% | 15 | 11 | +7.8% | 15 |
| FY19E $20.14 (FY18's) (2020-01-03 to 2020-01-24) | 4 | +73.9% | +55.3% to +81.8% | 4 | 4 | +79.6% | 4 |
| FY20E $23.01 (FY19's) (2020-01-31 to 2020-12-31) | 49 | -14.7% | -48.4% to +74.7% | 11 | 7 | +1.0% | 11 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +73.9% | +55.3% to +81.8% | 4 | 4 | +79.6% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +51.9% | +19.8% to +74.7% | 11 | 7 | +66.2% | 11 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | -13.5% | -27.8% to +8.7% | 0 | 0 | +25.3% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | -22.6% | -34.7% to -8.8% | 0 | 0 | -7.7% | 0 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | -41.5% | -48.4% to -31.9% | 0 | 0 | -16.1% | 0 |

Three years: none of 53 dates cleared the hurdle or beat SPY (-22.0% to +7.4%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -24.9% | -45.9% to -8.9% | 0 | 0 | -33.2% | 0 |
| FY20E $23.01 (FY19's) (2021-01-08 to 2021-01-29) | 4 | -36.8% | -45.9% to -36.2% | 0 | 0 | -21.7% | 0 |
| FY21E $41.83 (FY20's) (2021-02-04 to 2021-12-31) | 48 | -24.6% | -41.3% to -8.9% | 0 | 0 | -33.6% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | -36.8% | -45.9% to -36.2% | 0 | 0 | -21.7% | 0 |
| latest print Q4 2020 (2021-02-04 to 2021-04-23) | 12 | -37.9% | -41.3% to -34.6% | 0 | 0 | -27.1% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | -27.4% | -39.2% to -22.5% | 0 | 0 | -36.1% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -20.5% | -24.9% to -16.0% | 0 | 0 | -34.2% | 0 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | -14.4% | -24.2% to -8.9% | 0 | 0 | -31.6% | 0 |

Three years: none of 52 dates cleared the hurdle and 3 beat SPY (-6.3% to +36.0%).

## What the 2018-2021 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Median vs SPY | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP, all | 157 | -11.7% | -20.4 points | 67 | 63 | 67 |
| CHEAP, 2018 | 4 | +46.9% | +30.0 points | 4 | 4 | 4 |
| CHEAP, 2019-02-01 to 2020-04-09 | 63 | +81.9% | +31.6 points | 63 | 59 | 63 |
| CHEAP, 2020-04-17 to 2021-12-31 | 90 | -24.4% | -38.8 points | 0 | 0 | 0 |
| FAIR, all | 1 | +132.8% | +75.2 points | 1 | 1 | 0 |
| RICH, all | 51 | +66.9% | +41.3 points | 46 | 51 | 0 |

- **The class was late twice.** RICH failed on all 51 dates to January 2019. CHEAP then held on every date to 2020-04-09 and failed on all 90 after it, 87 of them with a two-year loss. The class did not change once from
  2019-02-01 to the end of 2021, while the price more than doubled.
- **CHEAP could not turn off.** The window kept 2013 at 421x or more and 2015 at about 230x or more, so 72-148x always looked low, and the FY2020 EPS raised the bar again in February 2021. Leaving the two thin years out would
  have moved only 23 classes, none after October 2020, so the thin years alone do not explain 2021: FY2020's EPS of $41.83 as the base does as much. Neither is a reason to change a rule.
- **BUY was the only tier for 153 dates in a row** and its results run from +109% to -48%: the tier says nothing about when.
- **Price ranked returns strongly** (-0.74 over the range, -0.87 inside 2020), in the opposite direction inside 2018 (+0.42) and 2021 (+0.44). The adjusted gap ranked at -0.37 over all, the wrong sign. Rank figures over a range with one
  peak mostly restate the peak.
- **What the prints showed while the class stood still:** the guide midpoint fell from +33.5% (February 2021) to +8.1% (October 2021) excluding currency, and expenses outgrew net sales from the Q2 2021 print. The start-up-year thresholds
  score both as BASE. That is a hypothesis for other tickers and periods, never a rule for this one.
- **Drawdown.** 142 of 209 dates fell more than 25% from a peak inside two years, 61 more than 50%, 56.1% at most.
- **Landing.** The two-year price fell nearest BEAR on 87 dates, BASE on 73 and BULL on 49.
- **Few independent tests.** Neighbouring weeks overlap by almost their whole window: the range holds about one rise and one fall of one stock.
- **The kind held:** DURABLE then and in the 2026 profile (risk 2, now 1). Label only.
